from .cache import fetch_profile_api, fetch_status_api
from datetime import datetime, timezone
from fastapi.responses import Response
from collections import defaultdict
from collections import Counter
import matplotlib.pyplot as plt
import numpy as np
import random
import json
import io


def personal_data(username: str) -> dict[str, str | int] | None:
    try:
        data = fetch_profile_api("user.info", (("handles", username), ("checkHistoricHandles", "false")))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    user = data["result"][0]

    r_data = {
        "first_name": user.get("firstName", ""),
        "last_name": user.get("lastName", ""),
        "country": user.get("country", ""),
        "city": user.get("city", ""),
        "rating": user.get("rating", 0),
        "max_rating": user.get("maxRating", 0),
        "rank": user.get("rank", "unrated"),
        "contribution": user.get("contribution", 0),
        "organization": user.get("organization", "")
    }

    return r_data


def rating_history(username: str) -> dict[str, str | int | list] | None:
    try:
        data = fetch_profile_api("user.rating", (("handle", username),))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    history = data["result"]

    ratings = [{
        "contest_id": contest["contestId"],
        "contest_name": contest["contestName"],
        "rank": contest["rank"],
        "old_rating": contest["oldRating"],
        "new_rating": contest["newRating"],
    } for contest in history]

    r_data = {
        "total_count": len(history),
        "contests": ratings
    }

    return r_data


def rating_stats(username: str):
    try:
        data = fetch_profile_api("user.rating", (("handle", username),))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    history = data["result"]

    ratings = [contest["newRating"] for contest in history]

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


def submissions(username: str, start: int = None, count: int = None):
    params = [("handle", username)]
    if start is not None:
        params.append(("from", start))
    if count is not None:
        params.append(("count", count))

    try:
        data = fetch_status_api("user.status", tuple(params))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    fixed_data = []
    for contest in subms:
        contest_id = contest.get("contestId")
        index = contest["problem"]["index"]

        fixed_data.append({
            "contest_id": contest_id,
            "index": index,
            "name": contest["problem"]["name"],
            "rating": contest["problem"].get("rating"),
            "tags": contest["problem"]["tags"],
            "verdict": contest.get("verdict"),
            "programming_language": contest["programmingLanguage"],
            "submitted_at": datetime.fromtimestamp(
                contest["creationTimeSeconds"], tz=timezone.utc
            ).isoformat(),
            "link": f"https://codeforces.com/contest/{contest_id}/problem/{index}" if contest_id else None
        })

    response = {
        "total_submissions": len(fixed_data),
        "submissions": fixed_data
    }

    return response


def verdict_submissions(username: str, start: int = None, count: int = None):
    params = [("handle", username)]
    if start is not None:
        params.append(("from", start))
    if count is not None:
        params.append(("count", count))

    try:
        data = fetch_status_api("user.status", tuple(params))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    subms = data["result"]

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
        contest_id = contest.get("contestId")
        index = problem["index"]

        grouped_subs[target_key]["count"] += 1
        grouped_subs[target_key]["submissions"].append({
            "contest_id": contest_id,
            "index": index,
            "name": problem["name"],
            "rating": problem.get("rating"),
            "tags": problem["tags"],
            "verdict": verdict,
            "programming_language": contest["programmingLanguage"],
            "submitted_at": datetime.fromtimestamp(
                contest["creationTimeSeconds"], tz=timezone.utc
            ).isoformat(),
            "link": f"https://codeforces.com/contest/{contest_id}/problem/{index}" if contest_id else None
        })

    response = {
        "total_submissions": len(subms),
        "submissions": grouped_subs
    }

    return response


def language_submissions(username: str, start: int = None, count: int = None):
    params = [("handle", username)]
    if start is not None:
        params.append(("from", start))
    if count is not None:
        params.append(("count", count))

    try:
        data = fetch_status_api("user.status", tuple(params))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    subms = data["result"]
    grouped_subs = defaultdict(lambda: {"count": 0, "submissions": []})

    for contest in subms:
        lang = contest.get("programmingLanguage") or "Unknown"
        problem = contest["problem"]
        contest_id = contest.get("contestId")
        index = problem["index"]

        grouped_subs[lang]["count"] += 1
        grouped_subs[lang]["submissions"].append({
            "contest_id": contest_id,
            "index": index,
            "name": problem["name"],
            "rating": problem.get("rating"),
            "tags": problem["tags"],
            "verdict": contest.get("verdict"),
            "programming_language": lang,
            "submitted_at": datetime.fromtimestamp(
                contest["creationTimeSeconds"], tz=timezone.utc
            ).isoformat(),
            "link": f"https://codeforces.com/contest/{contest_id}/problem/{index}" if contest_id else None
        })

    return {
        "total_submissions": len(subms),
        "submissions": dict(grouped_subs)
    }


def rating_submissions(username: str, start: int = None, count: int = None):
    params = [("handle", username)]
    if start is not None:
        params.append(("from", start))
    if count is not None:
        params.append(("count", count))

    try:
        data = fetch_status_api("user.status", tuple(params))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    subms = data["result"]
    grouped_subs = defaultdict(lambda: {"count": 0, "submissions": []})
    seen = set()

    for contest in subms:
        if contest.get("verdict") != "OK":
            continue

        problem = contest["problem"]
        rating = str(problem["rating"]) if problem.get("rating") is not None else "unrated"
        contest_id = contest.get("contestId")
        index = problem["index"]
        prob_id = f"{contest_id or contest.get('problemsetName')}{index}"

        if prob_id in seen:
            continue
        seen.add(prob_id)

        grouped_subs[rating]["count"] += 1
        grouped_subs[rating]["submissions"].append({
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
            "link": f"https://codeforces.com/contest/{contest_id}/problem/{index}" if contest_id else None
        })

    return {
        "total_submissions": sum(v["count"] for v in grouped_subs.values()),
        "submissions": dict(grouped_subs)
    }


def submission_tags(username: str):
    try:
        data = fetch_status_api("user.status", (("handle", username),))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    seen = set()
    tags_list = []

    for contest in subms:
        if contest.get("verdict") != "OK":
            continue
        prob_id = f"{contest.get('contestId') or contest.get('problemsetName')}{contest['problem']['index']}"
        if prob_id in seen:
            continue
        seen.add(prob_id)
        tags_list.append(contest["problem"]["tags"])

    tag_counts = Counter(tag for sublist in tags_list for tag in sublist)

    sorted_tags = dict(tag_counts.most_common())

    return sorted_tags


def grouped_submission_tags(username: str):
    try:
        data = fetch_status_api("user.status", (("handle", username),))
    except Exception:
        return None

    if data["status"] == "FAILED":
        return None

    subms = data["result"]

    seen = set()
    grouped_tags = defaultdict(lambda: {"count": 0, "submissions": []})

    for contest in subms:
        if contest.get("verdict") != "OK":
            continue

        problem = contest["problem"]
        contest_id = contest.get("contestId")
        index = problem["index"]
        prob_id = f"{contest_id or contest.get('problemsetName')}{index}"

        if prob_id in seen:
            continue
        seen.add(prob_id)

        sub_obj = {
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
            "link": f"https://codeforces.com/contest/{contest_id}/problem/{index}" if contest_id else None
        }

        for tag in problem["tags"]:
            grouped_tags[tag]["count"] += 1
            grouped_tags[tag]["submissions"].append(sub_obj)

    sorted_tags = dict(
        sorted(grouped_tags.items(), key=lambda item: item[1]["count"], reverse=True)
    )

    return sorted_tags


def unsolved(username: str):
    try:
        data = fetch_status_api("user.status", (("handle", username),))
    except Exception:
        return None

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


def random_unsolved_problem(username: str):
    data = unsolved(username=username)

    if not data:
        return None

    unsolved_problems = data.get("submissions")

    random_problem = random.choice(unsolved_problems) if unsolved_problems else None

    return random_problem