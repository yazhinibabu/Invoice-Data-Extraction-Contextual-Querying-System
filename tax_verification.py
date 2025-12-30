import requests
import json

# CONFIGURATION
API_ENDPOINT_TEMPLATE = "https://gst-return-status.p.rapidapi.com/free/gstin/{}"
API_KEY = "bad2f6b99amsh91c2a78b0d346efp147367jsne20b085ccd03"
API_HOST = "gst-return-status.p.rapidapi.com"

def verify_gstin(gstin):
    url = API_ENDPOINT_TEMPLATE.format(gstin)
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": API_HOST,
        "x-rapidapi-key": API_KEY
    }

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        try:
            return response.json()
        except json.JSONDecodeError:
            # Try to parse manually
            return json.loads(response.text)
    else:
        return {"error": response.text}

# MAIN LOGIC
if __name__ == "__main__":
    gstin_input = input("Enter GSTIN to verify: ").strip()
    result = verify_gstin(gstin_input)

    print("\n✅ GSTIN Verification Result:")
    print(json.dumps(result, indent=4))