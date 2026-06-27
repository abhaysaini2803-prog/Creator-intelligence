import requests

response = requests.post(
    "http://127.0.0.1:8000/analyze",
    json={
        "script": "This is a test script."
    }
)

print(response.status_code)
print(response.text)