import urllib.request
import urllib.parse
import json

test_files = [
    "File:Black galaxy.jpg",
    "File:Polished granite surface.jpg",
    "File:Carrara marble texture.jpg",
    "File:Beige marble texture.jpg",
    "File:White marble texture.jpg",
    "File:Granite (surface).jpg"
]

titles_param = "|".join([urllib.parse.quote(f) for f in test_files])
url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={titles_param}&prop=imageinfo&iiprop=url|size|extmetadata&format=json"

req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode('utf-8'))

for page_id, page in data.get('query', {}).get('pages', {}).items():
    title = page.get('title')
    info = page.get('imageinfo', [{}])[0]
    print(f"Title: {title}")
    print(f"  URL: {info.get('url')}")
    meta = info.get('extmetadata', {})
    license_name = meta.get('LicenseShortName', {}).get('value', 'Unknown')
    artist = meta.get('Artist', {}).get('value', 'Unknown')
    print(f"  License: {license_name} | Artist: {artist}")
