import urllib.request
import urllib.parse
import json
import time

title = 'File:Iguana Green Granite (gneiss) (quarry near Messias Targino, Rio Grande do Norte, Brazil) 2 (34007090385).jpg'
url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(title)}&prop=imageinfo&iiprop=url|size|extmetadata&format=json"

req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode('utf-8'))
for pid, page in data['query']['pages'].items():
    img_url = page['imageinfo'][0]['url']
    print("Green Granite URL:", img_url)
    img_req = urllib.request.Request(img_url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0'})
    img_data = urllib.request.urlopen(img_req).read()
    with open('static/img/materials/granite_hassan_green.jpg', 'wb') as f:
        f.write(img_data)
    print("Saved granite_hassan_green.jpg bytes:", len(img_data))
