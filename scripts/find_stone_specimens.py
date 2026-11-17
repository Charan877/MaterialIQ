import urllib.request
import urllib.parse
import json

def search_files(term):
    url = 'https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=' + urllib.parse.quote(term) + '&srnamespace=6&srlimit=8&format=json'
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0'})
    res = urllib.request.urlopen(req)
    data = json.loads(res.read().decode('utf-8'))
    return [item['title'] for item in data.get('query', {}).get('search', [])]

queries = [
    'James St. John granite commercial stone',
    'James St. John black granite',
    'James St. John marble commercial stone',
    'James St. John Rapakivi granite',
    'wood veneer texture plywood macro',
    'ceramic tile texture macro'
]

for q in queries:
    print(f"=== {q} ===")
    for title in search_files(q):
        print("  ", title)
