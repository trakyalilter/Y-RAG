import requests
import json

url = "http://127.0.0.1:8000/query"
payload = {
    "prompt": "If I send the value 5 to register R122 in Contouring, what exactly happens for Camera 1 and Camera 2?",
    "category": "Contouring"
}

print("Testing streaming response...")
response = requests.post(url, json=payload, stream=True)

if response.status_code == 200:
    for line in response.iter_lines():
        if line:
            decoded_line = line.decode('utf-8')
            if decoded_line.startswith("data: "):
                data = json.loads(decoded_line[6:])
                if "answer" in data:
                    print(data["answer"], end="", flush=True)
                elif "sources" in data:
                    print(f"\nSources: {data['sources']}\nAnswer: ")
    print("\n\nTest complete.")
else:
    print(f"Error: {response.status_code}")
