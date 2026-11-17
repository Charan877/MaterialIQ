import urllib.request
import urllib.parse
import json

def search(q):
    url = 'https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=' + urllib.parse.quote(q) + '&srnamespace=6&srlimit=10&format=json'
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0'})
    res = urllib.request.urlopen(req)
    return json.loads(res.read().decode('utf-8'))['query']['search']

terms = [
    '"James St. John" "black granite"',
    '"James St. John" "gabbro" commercial',
    '"James St. John" "green granite"',
    '"James St. John" "India" granite',
    '"James St. John" "diabase" commercial',
    '"James St. John" "norite" commercial'
]

for t in terms:
    print("---", t, "---")
    for r in search(t):
        print("  ", r['title'])
