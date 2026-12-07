import requests

url = "https://api.github.com/repos/psf/requests"
response = requests.get(url)

print(response.status_code)   # attribute: a stored value, no ()
data = response.json()        # method: an action, needs ()
#print(data)        
print(data.get("owner_name"))
print(data.get("description"))
print(data["name"])              # name
print(data["watchers"])              # stars: find the key whose value is 54877
print(data["owner"]["login"])     # owner's login, inside the owner dictionary
print(data["owner_name"])     # run this once, read the error, then comment it out