import requests
import time 
import json
import logging


# goal - get some info for several github repos
# program to build the github url > call API > if succeed - pick out the fields > else - record error
# define a function for repetitive task of creating url, calling api, picking fields or logging error
# having a collection of data which is repo names and looping it 

# logging config setup
logging.basicConfig(
                 filename="repo_checker.log", 
                 level=logging.INFO,
                 format="%(asctime)s %(levelname)s %(message)s"
                 )

# function 
def get_repo_info(repo: str) -> dict:
    url = f"https://api.github.com/repos/{repo}"

    for attempt in range(1, 4):
        try:
            response = requests.get(url, timeout=10)
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            if attempt == 3:
                return {
                    "repo": repo,
                    "ok": False,
                    "status": None,
                    "error": "network error after 3 attempts",
                }
            wait = 2 ** (attempt - 1)  # 1s after attempt 1, 2s after attempt 2
            logging.warning(f"{repo}: attempt {attempt} failed, retrying in {wait}s")
            time.sleep(wait)
            continue
        if response.status_code >= 500:
            if attempt == 3:
                return {
                    "repo": repo,
                    "ok": False,
                    "status": response.status_code,
                    "error": "server error after 3 attempts",
                }
            wait = 2 ** (attempt - 1)
            logging.warning(f"{repo}: server returned {response.status_code}, retrying in {wait}s")
            time.sleep(wait)
            continue
        break
    if response.status_code == 200:
        try:
            data = response.json()
        except requests.exceptions.JSONDecodeError:
            return {
                "repo": repo,
                "ok": False,
                "status": response.status_code,
                "error": "Invalid json response",
            }
        return {
            "repo": repo,
            "ok": True,
            "name": data["name"],
            "stars": data["stargazers_count"],
            "language": data.get("language"),
            "description": data.get("description"),
        }
    else:
        try:
            message = response.json().get("message", "http error")
        except requests.exceptions.JSONDecodeError:
            message = "No readable message"
        return {
            "repo": repo,
            "ok": False,
            "status": response.status_code,
            "error": message,
        }


repos = [
    "psf/requests",
    "fastapi/fastapi",
    "pydantic/pydantic",
    "hk-fake/does-not-exist",
]

results = []

for repo in repos:
    start = time.perf_counter()
    result = get_repo_info(repo)
    elapsed = time.perf_counter() - start
    result["seconds"] = round(elapsed, 2)
    results.append(result)
    if result["ok"]:
        logging.info(f"{result['name']} | {result['stars']} stars | {result['language']} | {result['description'] or 'No description'} | took {elapsed:.2f}s")
    else:
        logging.error(f"{result['repo']} | FAILED | status {result['status']} | error {result['error']} | took {elapsed:.2f}s")

# writing the results in json         
with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"Saved {len(results)} results to results.json")

succeeded = 0
succeeded = sum(1 for result in results if result["ok"])
failed = len(results) - succeeded
print(f"{succeeded} succeeded, {failed} failed")
logging.info(f"Run complete: {succeeded} succeeded, {failed} failed")