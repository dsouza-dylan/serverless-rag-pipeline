import requests

url = "https://rzdr5jta6i.execute-api.us-east-1.amazonaws.com/upload"

headers = {
    "filename": "resume.pdf"
}

with open("data/resume.pdf", "rb") as file:
    response = requests.post(
        url,
        data=file.read(),
        headers=headers
    )

print(response.status_code)
print(response.text)