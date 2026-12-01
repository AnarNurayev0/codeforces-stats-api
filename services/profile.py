from datetime import datetime, timezone, timedelta
from fastapi.responses import Response
from collections import Counter
import matplotlib.pyplot as plt
import numpy as np
import requests
import json
import io

def personal_data(username:str) -> dict[str, str | int]:
    
    data = requests.get(f"https://codeforces.com/api/user.info?handles={username}&checkHistoricHandles=false").json()   

    # fixed_data = json.dumps(data, indent=4, sort_keys=True)
    
    # print(data)

    if data["status"] == "FAILED":
        return None

    user = data["result"][0]

    r_data = {
        "first_name": user.get("firstName", ""),
        "last_name": user.get("lastName", ""),
        "country": user.get("country", ""),
        "city": user.get("city", ""),
        "rating": user.get("rating", 0),
        "rank": user.get("rank", ""),
        "contribution": user.get("contribution", 0),
        "organization": user.get("organization", "")
    }
 
    return r_data
    # return (fixed_data)


def rating_history(username:str) -> dict[str, str | int | list]:

    data = requests.get(f"https://codeforces.com/api/user.rating?handle={username}").json()

    if data["status"] == "FAILED":
            return None
    
    history = data["result"]

    ratings = [{
         "contest_id": contest['contestId'],
         "contest_name": contest["contestName"],
         "rank": contest["rank"],
         "old_rating": contest["oldRating"],
         "new_rating": contest["newRating"],
    } for contest in history]

    r_data = {
        "total_count": len(history),
        "contests": ratings
    }

    # fixed_data = json.dumps(r_data, indent=4, sort_keys=False)
    # print(r_data)

    return r_data


def rating_stats(username:str):
     
    data = requests.get(f"https://codeforces.com/api/user.rating?handle={username}").json()
    
    if data["status"] == "FAILED":
            return None
    
    history = data["result"]

    ratings = [contest["oldRating"] for contest in history]

    arr = np.array(ratings)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(range(1, len(arr) + 1), arr, marker="o", color="#2563eb", linewidth=2)
    ax.set_title(f"{username} - Rating History")
    ax.set_xlabel("Contest #")
    ax.set_ylabel("Rating")
    ax.grid(True, linestyle="--", alpha=0.5)

    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)

    return Response(content=buf.getvalue(), media_type="image/png")



def submissions(username:str):

    data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()

    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    count = (len(subms) - 1)

    # print(subms)

    fixed_data =[{
        "contest_id": contest["contestId"],
        "index": contest["problem"]["index"],
        "name": contest["problem"]["name"],
        "rating": contest["problem"]["rating"] if "rating" in contest["problem"] else None,
        "tags": contest["problem"]["tags"],
        "verdict": contest["verdict"],
        "programming_language": contest["programmingLanguage"],
        "submitted_at": datetime.fromtimestamp(
            contest["creationTimeSeconds"], tz=timezone.utc
        ).isoformat(),

    } for contest in subms]

    response = {
        "total_submissions": count,
        "submissions": fixed_data
    }

    # print(count)

    # fixed_data = json.dumps(subms, indent=4, sort_keys=False)
    # print(fixed_data)

    return response


def submission_tags(username:str):

    data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()
    
    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    tags_list =[contest["problem"]["tags"] for contest in subms]

    # print(fixed_data)

    tag_counts = Counter(tag for sublist in tags_list for tag in sublist)
    
    sorted_tags = dict(tag_counts.most_common())
    
    # fixed_sorted_tags = json.dumps(sorted_tags, indent=4, sort_keys=False)
    
    return sorted_tags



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

# contests()