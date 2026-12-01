import requests

def health_check():

    data = requests.get(f"https://codeforces.com/api/system.status").json()

    if data['status'] == "OK":
        return True


# health_check()