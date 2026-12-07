'''
import requests

url = "https://api.github.com/repos/psf/requests"
response = requests.get(url)

print(response.status_code)   # attribute: a stored value, no ()
data = response.json()        # method: an action, needs ()
#print(data)        
print(data.get("owner_name"))
print(data.get("description"))
print(data["name"])              # name
print(data["stargazers_count"])              # stars: find the key whose value is 54877
print(data["owner"]["login"])     # owner's login, inside the owner dictionary
print(data["owner_name"])     # run this once, read the error, then comment it out '''



import requests
import time 

# goal - get some info for several github repos
# program to build the github url > call API > if succeed - pick out the fields > else - record error
# define a function for repitive task of creating url, calling api, picking fields or logging error
# having a collection of data which is repo names and looping it 

'''def get_repo_info(repo: str) -> dict:
    url = f"https://api.github.com/repos/{repo}"
    try:
        response = requests.get(url, timeout=4)
    except requests.exceptions.Timeout:
        return {"repo": repo, "ok": False, "status": None, "error": "timeout"}
    except requests.exceptions.ConnectionError:
        return {"repo": repo, "ok": False, "status": None, "error": "connection error"}'''

def get_repo_info(repo: str) -> dict:
    url = f"https://api.github.com/repos/{repo}"

    for attempt in range(1, 4):
        try:
            response = requests.get(url, timeout=10)
            break  # success: leave the retry loop
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            if attempt == 3:
                return {
                    "repo": repo,
                    "ok": False,
                    "status": None,
                    "error": "network error after 3 attempts",
                }
            wait = 2 ** (attempt - 1)  # 1s after attempt 1, 2s after attempt 2
            print(f"{repo}: attempt {attempt} failed, retrying in {wait}s")
            time.sleep(wait)

    if response.status_code == 200:
        data = response.json()
        return {
            "repo": repo,
            "ok": True,
            "name": data["name"],
            "stars": data["stargazers_count"],
            "language": data.get("language"),
            "description": data.get("description"),
        }
    else:
        return {
            "repo": repo,
            "ok": False,
            "status": response.status_code,
            "error": response.json().get("message", "http error"),
        }

repos = [
    "psf/requests",
    "fastapi/fastapi",
    "pydantic/pydantic",
    "hk-fake/does-not-exist",
]

for repo in repos:
    start = time.perf_counter()
    result = get_repo_info(repo)
    elapsed = time.perf_counter() - start
    print(f"{repo} took {elapsed:.2f} seconds")
    if result["ok"]:
        print(f"{result['name']} | {result['stars']} stars | {result['language']} | {result['description'] or 'No description'}")
    else:
        print(f"{result['repo']} | FAILED | status {result['status']} | error {result['error']}")


# Server error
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
            print(f"{repo}: attempt {attempt} failed, retrying in {wait}s")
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
            print(f"{repo}: server returned {response.status_code}, retrying in {wait}s")
            time.sleep(wait)
            continue
        if response.status_code == 200:
            data = response.json()
            return {
                "repo": repo,
                "ok": True,
                "name": data["name"],
                "stars": data["stargazers_count"],
                "language": data.get("language"),
                "description": data.get("description"),
            }
        else:
            return {
                "repo": repo,
                "ok": False,
                "status": response.status_code,
                "error": response.json().get("message", "http error"),
            }
        break
repos = [
    "psf/requests",
    "fastapi/fastapi",
    "pydantic/pydantic",
    "hk-fake/does-not-exist",
]

for repo in repos:
    start = time.perf_counter()
    result = get_repo_info(repo)
    elapsed = time.perf_counter() - start
    print(f"{repo} took {elapsed:.2f} seconds")
    if result["ok"]:
        print(f"{result['name']} | {result['stars']} stars | {result['language']} | {result['description'] or 'No description'}")
    else:
        print(f"{result['repo']} | FAILED | status {result['status']} | error {result['error']}")
    