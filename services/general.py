from . import profile as p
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

def compare(user1:str, user2:str):

    user1_profile = p.personal_data(username=user1)
    user2_profile = p.personal_data(username=user2)

    user1_submissions = p.submissions(username=user1)
    user2_submissions = p.submissions(username=user2)

    user1_subs_count = user1_submissions.get("total_submissions")
    user2_subs_count = user2_submissions.get("total_submissions")

    user1_submissions_acc = p.verdict_submissions(username=user1)
    user2_submissions_acc = p.verdict_submissions(username=user2)

    user1_unique_acc_count = len({
    f"{sub.get('contest_id')}_{sub.get('index')}"
    for sub in user1_submissions_acc.get("submissions", {}).get("acc_subs", {}).get("submissions", [])
    })

    user2_unique_acc_count = len({
        f"{sub.get('contest_id')}_{sub.get('index')}"
        for sub in user2_submissions_acc.get("submissions", {}).get("acc_subs", {}).get("submissions", [])
    })
        
    user1_acc_rate = float(f"{(user1_unique_acc_count / user1_subs_count):.3f}")
    user2_acc_rate = float(f"{(user2_unique_acc_count / user2_subs_count):.3f}")

    user1_contest_count = p.rating_history(username=user1).get("total_count")
    user2_contest_count = p.rating_history(username=user2).get("total_count")

    user1_unsolved_count = p.unsolved(username=user1).get("count")
    user2_unsolved_count = p.unsolved(username=user2).get("count")

    """
    rank_order = [
        "unrated",
        "newbie",
        "pupil",
        "specialist",
        "expert",
        "candidate master",
        "master",
        "international master",
        "grandmaster",
        "international grandmaster",
        "legendary grandmaster",
    ]
    """

    data = {
        "versus": [user1, user2],
        "data":{
            "current_rating": {
                user1: user1_profile.get("rating"), 
                user2: user2_profile.get("rating"),
                "winner": user1 if user1_profile.get("rating", 0) > user2_profile.get("rating", 0) else ("draw" if user1_profile.get("rating", 0) == user2_profile.get("rating", 0) else user2)},
            "max_rating": {
                user1: user1_profile.get("max_rating"), 
                user2: user2_profile.get("max_rating"),
                "winner": user1 if user1_profile.get("max_rating", 0) > user2_profile.get("max_rating", 0) else ("draw" if user1_profile.get("max_rating", 0) == user2_profile.get("max_rating", 0) else user2)},
            "solved_count": {
                user1: user1_unique_acc_count,
                user2: user2_unique_acc_count,
                "winner": user1 if user1_unique_acc_count > user2_unique_acc_count else ("draw" if user1_unique_acc_count == user2_unique_acc_count else user2)},
            "ac_rate": {
                user1: user1_acc_rate,  
                user2: user2_acc_rate,  
                "winner": user1 if user1_acc_rate > user2_acc_rate else ("draw" if user1_acc_rate == user2_acc_rate else user2)},
            "contest_count": {
                user1: user1_contest_count,
                user2: user2_contest_count,
                "winner":user1 if user1_contest_count > user2_contest_count else ("draw" if user1_contest_count == user2_contest_count else user2)},
            "unsolved_count": {
                user1: user1_unsolved_count,
                user2: user2_unsolved_count,
                "winner": user1 if user2_unsolved_count > user1_contest_count else ("draw" if user2_unsolved_count == user1_unsolved_count else user2)},
        }
    }

    return data
