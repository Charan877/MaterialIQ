import urllib.request
import urllib.parse
import json

queries = [
    ("drawer_slides", "File:Ball-bearing drawer slide.jpg OR drawer runner metal OR \"drawer slide\""),
    ("plywood_veneer", "File:Birch plywood edge.jpg OR \"plywood edge\" OR \"plywood layers\""),
    ("toilet_bowl", "File:Ceramic toilet bowl.jpg OR \"toilet bowl\" ceramic"),
    ("basin_faucet", "File:Water tap chrome.jpg OR \"chrome faucet\" basin")
]

for label, q in queries:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(q)}&srnamespace=6&srlimit=5&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        print(f"=== {label} ===")
        for item in data.get('query', {}).get('search', []):
            print("  ", item['title'])
    except Exception as e:
        print(f"Error {label}: {e}")
