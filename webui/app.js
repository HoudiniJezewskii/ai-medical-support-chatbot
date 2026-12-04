fetch("/health")
  .then((response) => response.json())
  .then((data) => {
    document.getElementById("status").textContent = "Server status: " + data.status;
  })
  .catch(() => {
    document.getElementById("status").textContent = "Could not reach the server.";
  });