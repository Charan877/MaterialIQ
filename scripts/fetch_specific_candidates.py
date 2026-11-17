import urllib.request
import urllib.parse
import json
import os

candidates = [
    ("quartz_countertop_slab.png", "File:Quartz Countertops Slab.png"),
    ("paint_swatch.jpg", "File:Paint Swatch.jpg"),
    ("paint_swatches_fan.jpg", "File:Paint swatches.jpg"),
    ("furniture_hinge.jpg", "File:Furniture hinge Slide-on.JPG"),
    ("ceramic_tile_white.jpg", "File:Ceramic tile rectangle white fabric pattern.jpg"),
    ("ceramic_tile_cream.jpg", "File:Ceramic tile rectangle cream color fabric patter.jpg")
]

for local_name, title in candidates:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(title)}&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=800&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        pages = data['query']['pages']
        for pid, page in pages.items():
            if 'imageinfo' in page and len(page['imageinfo']) > 0:
                thumb = page['imageinfo'][0].get('thumburl') or page['imageinfo'][0].get('url')
                print(f"Downloading {local_name} from {thumb}...")
                img_req = urllib.request.Request(thumb, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
                img_data = urllib.request.urlopen(img_req).read()
                with open(f"static/img/materials/{local_name}", "wb") as f:
                    f.write(img_data)
                print(f"  Saved {local_name} ({len(img_data)} bytes)")
    except Exception as e:
        print(f"Error {title}: {e}")
