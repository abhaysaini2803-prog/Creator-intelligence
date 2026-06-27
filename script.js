async function analyze() {
    console.log("Analyze button clicked");

    const script = document.getElementById("script").value;

    console.log("Sending request...");

    const response = await fetch("http://127.0.0.1:8000/test-analyze", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ script })
    });

    console.log(response);

    const data = await response.json();

    console.log(data);

    document.getElementById("result").textContent =
        JSON.stringify(data, null, 2);
}