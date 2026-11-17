import urllib.request
import urllib.parse
import json
import time

searches = [
    ("quartz", "engineered stone slab texture OR quartz slab"),
    ("plywood", "plywood sheets stacked OR plywood edge"),
    ("tile", "ceramic tile texture OR porcelain tile"),
    ("hinge", "concealed hinge cabinet OR cup hinge"),
    ("toilet", "white ceramic toilet bowl"),
    ("tap", "chrome mixer tap faucet"),
    ("paint", "paint roller wall OR paint swatch")
]

for key, q in searches:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(q)}&srnamespace=6&srlimit=5&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        print(f"=== {key} ===")
        for item in data.get('query', {}).get('search', []):
            print("  ", item['title'])
    except Exception as e:
        print(f"Error {key}: {e}")
    time.sleep(1.2)
