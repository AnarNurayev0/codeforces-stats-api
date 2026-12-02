import requests
import json

def contests():

    data = requests.get(f"https://codeforces.com/api/contest.list?gym=false").json()
     
    if data["status"] == "FAILED":
        return None

    contests = data["result"]

    upcoming_contests = [{
        "id": contest["id"],
        "name": contest["name"],
        "type": contest["type"],
        "status": "UPCOMING",
        "link": f"https://codeforces.com/contest/{contest["id"]}"
    } for contest in contests if contest["phase"] == "BEFORE"]

    active_contests = [{
        "id": contest["id"],
        "name": contest["name"],
        "type": contest["type"],
        "status": "ACTIVE",
        "link": f"https://codeforces.com/contest/{contest["id"]}"
    } for contest in contests if contest["phase"] == "CODING"]

    finished_contests = [{
        "id": contest["id"],
        "name": contest["name"],
        "type": contest["type"],
        "status": "FINISHED",
        "link": f"https://codeforces.com/contest/{contest["id"]}"
    } for contest in contests if contest["phase"] == "FINISHED"]

    r_data = {
        "upcoming_contests": upcoming_contests,
        "active_contests": active_contests,
        "finished_contests": finished_contests
    }

    # r_data = json.dumps(r_data, indent=4, sort_keys=False)

    # print(r_data)
    return r_data




def users():

    data = requests.get("https://codeforces.com/api/user.ratedList?activeOnly=true&includeRetired=false").json()

    if data["status"] == "FAILED":
            return None
    
    users = data["result"]

    fixed_users = [{
        "username": user["handle"],
        "rating": user["rating"],
        "rank": user["rank"],
        "country": user["country"] if "country" in user else "",
    }for user in users] 

    r_data = {
        "count": len(users),
        "users": fixed_users
    }
    
    # r_data = json.dumps(fixed_users, indent=4, sort_keys=False)
    
    # return fixed_users
    return r_data