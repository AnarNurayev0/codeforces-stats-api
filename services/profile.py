from datetime import datetime, timezone, timedelta
from fastapi.responses import Response
from collections import defaultdict
from collections import Counter
import matplotlib.pyplot as plt
import numpy as np
import requests
import random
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



def submissions(username:str, start:int, count:int):

    if start and count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}&count={count}").json() 
    elif start:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}").json() 
    elif count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&count={count}").json() 
    else:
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
        "link": f"https://codeforces.com/contest/{contest["contestId"]}/problem/{contest["problem"]["index"]}"

    } for contest in subms]

    response = {
        "total_submissions": count,
        "submissions": fixed_data
    }

    # print(count)

    # fixed_data = json.dumps(subms, indent=4, sort_keys=False)
    # print(fixed_data)

    return response


def verdict_submissions(username:str, start:int, count:int):

    if start and count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}&count={count}").json() 
    elif start:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}").json() 
    elif count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&count={count}").json() 
    else:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()


    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    # count = (len(subms) - 1)

    # print(subms)

    VERDICT_KEYS = {
        "OK": "acc_subs",
        "WRONG_ANSWER": "wa_subs",
        "TIME_LIMIT_EXCEEDED": "tle_subs",
        "MEMORY_LIMIT_EXCEEDED": "mle_subs",
        "RUNTIME_ERROR": "re_subs",
        "COMPILATION_ERROR": "ce_subs",
    }

    all_keys = [*VERDICT_KEYS.values(), "others"]

    grouped_subs = {
        key: {"count": 0, "submissions": []}
        for key in all_keys
    }

    for contest in subms:
        verdict = contest.get("verdict")
        target_key = VERDICT_KEYS.get(verdict, "others")

        problem = contest["problem"]
        grouped_subs[target_key]["count"] += 1
        grouped_subs[target_key]["submissions"].append({
            "contest_id": contest.get("contestId"),
            "index": problem["index"],
            "name": problem["name"],
            "rating": problem.get("rating"),
            "tags": problem["tags"],
            "verdict": verdict,
            "programming_language": contest["programmingLanguage"],
            "submitted_at": datetime.fromtimestamp(
                contest["creationTimeSeconds"], tz=timezone.utc
            ).isoformat(),
            "link": f"https://codeforces.com/contest/{contest["contestId"]}/problem/{contest["problem"]["index"]}"
        })

    response = {
        "total_submissions": len(subms),
        "submissions": grouped_subs
    }

    # print(count)

    # fixed_data = json.dumps(subms, indent=4, sort_keys=False)
    # print(fixed_data)

    return response


def language_submissions(username:str, start:int, count:int):

    if start and count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}&count={count}").json() 
    elif start:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}").json() 
    elif count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&count={count}").json() 
    else:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()



    if data["status"] == "FAILED":
        return None

    subms = data["result"]
    grouped_subs = defaultdict(lambda: {"count": 0, "submissions": []})

    for contest in subms:
        lang = contest.get("programmingLanguage") or "Unknown"
        problem = contest["problem"]

        grouped_subs[lang]["count"] += 1
        grouped_subs[lang]["submissions"].append({
            "contest_id": contest.get("contestId"),
            "index": problem["index"],
            "name": problem["name"],
            "rating": problem.get("rating"),
            "tags": problem["tags"],
            "verdict": contest.get("verdict"),
            "programming_language": lang,
            "submitted_at": datetime.fromtimestamp(
                contest["creationTimeSeconds"], tz=timezone.utc
            ).isoformat(),
            "link": f"https://codeforces.com/contest/{contest["contestId"]}/problem/{contest["problem"]["index"]}"
        })

    return {
        "total_submissions": len(subms),
        "submissions": dict(grouped_subs)
    }


def rating_submissions(username:str, start:int, count:int):

    if start and count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}&count={count}").json() 
    elif start:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&from={start}").json() 
    elif count:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}&count={count}").json() 
    else:
        data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()



    if data["status"] == "FAILED":
        return None

    subms = data["result"]
    grouped_subs = defaultdict(lambda: {"count": 0, "submissions": []})

    for contest in subms:
        problem = contest["problem"]
        rating = str(problem["rating"]) if "rating" in problem else "unrated"

        grouped_subs[rating]["count"] += 1
        grouped_subs[rating]["submissions"].append({
            "contest_id": contest.get("contestId"),
            "index": problem["index"],
            "name": problem["name"],
            "rating": problem.get("rating"),
            "tags": problem["tags"],
            "verdict": contest.get("verdict"),
            "programming_language": contest["programmingLanguage"],
            "submitted_at": datetime.fromtimestamp(
                contest["creationTimeSeconds"], tz=timezone.utc
            ).isoformat(),
            "link": f"https://codeforces.com/contest/{contest["contestId"]}/problem/{contest["problem"]["index"]}"
        })

    return {
        "total_submissions": len(subms),
        "submissions": dict(grouped_subs)
    }



def submission_tags(username:str):

    data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()
    
    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    tags_list =[contest["problem"]["tags"] for contest in subms if contest["verdict"] == "OK"]

    # print(fixed_data)

    tag_counts = Counter(tag for sublist in tags_list for tag in sublist)
    
    sorted_tags = dict(tag_counts.most_common())
    
    # fixed_sorted_tags = json.dumps(sorted_tags, indent=4, sort_keys=False)
    
    return sorted_tags



def grouped_submission_tags(username:str):
     
    data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()
        
    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    tags_list =[contest["problem"]["tags"] for contest in subms if contest["verdict"] == "OK"]

    # print(fixed_data)

    tag_counts = Counter(tag for sublist in tags_list for tag in sublist)
    
    sorted_tags = dict(tag_counts.most_common())
    
    # fixed_sorted_tags = json.dumps(sorted_tags, indent=4, sort_keys=False)
    
    return sorted_tags



def unsolved(username: str):
    data = requests.get(f"https://codeforces.com/api/user.status?handle={username}").json()

    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    solved_ids = {
        f"{s.get('contestId') or s.get('problemsetName')}{s['problem']['index']}"
        for s in subms
        if s.get("verdict") == "OK"
    }

    unsolved_map = {}
    for contest in subms:
        problem = contest["problem"]
        contest_id = contest.get("contestId")
        index = problem["index"]
        prob_id = f"{contest_id or contest.get('problemsetName')}{index}"

        if prob_id not in solved_ids and prob_id not in unsolved_map:
            unsolved_map[prob_id] = {
                "contest_id": contest_id,
                "index": index,
                "name": problem["name"],
                "rating": problem.get("rating"),
                "tags": problem["tags"],
                "verdict": contest.get("verdict"),
                "programming_language": contest["programmingLanguage"],
                "submitted_at": datetime.fromtimestamp(
                    contest["creationTimeSeconds"], tz=timezone.utc
                ).isoformat(),
                "link": f"https://codeforces.com/contest/{contest_id}/problem/{index}" if contest_id else None,
            }

    unsolved_list = list(unsolved_map.values())

    return {
        "count": len(unsolved_list),
        "submissions": unsolved_list,
    }

def random_unsolved_problem(username:str):

    data = unsolved(username=username)

    unsolved_problems = data.get("submissions")

    random_problem = random.choice(unsolved_problems) if unsolved_problems else None

    return random_problem


