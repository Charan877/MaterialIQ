import urllib.request
import urllib.parse
import json
import time

cats = [
    ("Category:Marble_textures", "Marble Textures"),
    ("Category:Plywood", "Plywood"),
    ("Category:Medium-density_fibreboard", "MDF"),
    ("Category:Ceramic_tiles", "Ceramic Tiles"),
    ("Category:Hinges", "Hinges"),
    ("Category:Sanitary_fixtures", "Sanitary"),
    ("Category:Taps_(faucets)", "Taps / Faucets"),
    ("Category:Glass_sheets", "Glass Sheets")
]

results = {}

for cat, label in cats:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=categorymembers&cmtitle={urllib.parse.quote(cat)}&cmtype=file&cmlimit=12&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        members = [m['title'] for m in data.get('query', {}).get('categorymembers', [])]
        results[label] = members
        print(f"=== {label} ({len(members)}) ===")
        for m in members[:6]:
            print("  ", m)
    except Exception as e:
        print(f"Error {cat}: {e}")
    time.sleep(1.2)

with open('data/commons_categories.json', 'w') as f:
    json.dump(results, f, indent=2)
print("Saved to data/commons_categories.json")
