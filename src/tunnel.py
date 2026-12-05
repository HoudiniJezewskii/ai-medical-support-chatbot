"""Start a free Cloudflare quick tunnel so other browsers can reach the server.

This file downloads cloudflared, runs it as a subprocess, and reads the public URL from its output.
"""
import os
import re
import stat
import subprocess
import threading
import socket
import time
import urllib.request
from urllib.parse import urlparse
 
CLOUDFLARED_URL = (
    "https://github.com/cloudflare/cloudflared/releases/latest/download/"
    "cloudflared-linux-amd64"
)
CLOUDFLARED_PATH = "/tmp/cloudflared"
# Tunnel urls look like https://random-words-here.trycloudflare.com
URL_PATTERN = re.compile(r"https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com")
 
 
def download_cloudflared(path=None):
    """Download the cloudflared binary if it is not already there."""
    path = path or CLOUDFLARED_PATH
    if not os.path.exists(path):
        print("Downloading cloudflared...")
        urllib.request.urlretrieve(CLOUDFLARED_URL, path)
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
    return path
 
 
def wait_until_reachable(url, timeout=90):
    """Wait until the public URL actually answers
 
    A new tunnel hostname is not available by dns for a minute or so"
    """
    parsed = urlparse(url)
    host = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    request = urllib.request.Request(
        f"{url}/health", headers={"User-Agent": "Mozilla/5.0"}
    )
 
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            socket.getaddrinfo(host, port)
            with urllib.request.urlopen(request, timeout=5) as response:
                if response.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(2)
    return False
 
 
def start_tunnel(port=8000, timeout=45, ready_timeout=200):
    """Open a tunnel to localhost:<port>.
 
    Returns (process, public_url). Stop it later with: process.terminate()
    """
    process = subprocess.Popen(
        [download_cloudflared(), "tunnel", "--url", f"http://localhost:{port}",
         "--no-autoupdate"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,  # cloudflared prints its logs to stderr
        text=True,
    )
 
    found = {"url": None}
    log_lines = []
 
    def read_output():
        # Keep reading so cloudflareds output pipe never fills and freezes it
        for line in process.stdout:
            log_lines.append(line.strip())
            if found["url"] is None:
                match = URL_PATTERN.search(line)
                if match:
                    found["url"] = match.group(0)
 
    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
 
    deadline = time.time() + timeout
    while time.time() < deadline:
        if found["url"]:
            print("Tunnel created. Waiting for the link to go live...")
            if not wait_until_reachable(found["url"], ready_timeout):
                print("Warning: the link did not respond yet; try again shortly.")
            return process, found["url"]
        if process.poll() is not None:
            reader.join(timeout=2)  # let the last lines arrive
            raise RuntimeError(
                "cloudflared exited before giving a URL. Last output:\n"
                + "\n".join(log_lines[-5:])
            )
        time.sleep(0.5)
 
    process.terminate()
    raise RuntimeError("Timed out waiting for the tunnel URL.")
