import json

good = '{"name": "requests", "stars": 54877}'
bad = '<html><body>502 Bad Gateway</body></html>'

print(json.loads(good))
print(json.loads(bad))
