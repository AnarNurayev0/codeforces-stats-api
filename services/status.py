from .cache import fetch_status_api

def health_check():

    try:
        data = fetch_status_api("system.status", params_tuple=())
    except Exception:
        return False

    if data['status'] == "OK":
        return True
