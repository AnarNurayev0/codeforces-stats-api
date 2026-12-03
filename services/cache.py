from cachetools import TTLCache, cached
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

profile_cache = TTLCache(maxsize=256, ttl=300)
status_cache = TTLCache(maxsize=256, ttl=60)
general_cache = TTLCache(maxsize=64, ttl=600)


@cached(cache=profile_cache)
def fetch_profile_api(endpoint: str, params_tuple: tuple):
    res = requests.get(
        f"https://codeforces.com/api/{endpoint}",
        params=dict(params_tuple),
        headers=HEADERS,
        timeout=10,
    )
    if res.status_code != 200:
        raise ValueError("Codeforces API error")
    return res.json()


@cached(cache=status_cache)
def fetch_status_api(endpoint: str, params_tuple: tuple):
    res = requests.get(
        f"https://codeforces.com/api/{endpoint}",
        params=dict(params_tuple),
        headers=HEADERS,
        timeout=10,
    )
    if res.status_code != 200:
        raise ValueError("Codeforces API error")
    return res.json()


@cached(cache=general_cache)
def fetch_general_api(endpoint: str, params_tuple: tuple = ()):
    res = requests.get(
        f"https://codeforces.com/api/{endpoint}",
        params=dict(params_tuple),
        headers=HEADERS,
        timeout=10,
    )
    if res.status_code != 200:
        raise ValueError("Codeforces API error")
    return res.json()