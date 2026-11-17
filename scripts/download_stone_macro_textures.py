import urllib.request
import urllib.parse
import json
import time

files = [
    # Absolute Black
    ("granite_absolute_black.jpg", "File:Gabbronorite (\"Impala Black Granite\") (Bushveld Complex, 2.054-2.061 Ga, Paleoproterozoic; north of Rustenburg, North West Province, South Africa).jpg"),
    # Tan Brown
    ("granite_tan_brown.jpg", "File:\"Tan Brown Granite\" (porphyritic granite, Archean; Andhra Pradesh State, southern India) (14618910269).jpg"),
    # Hassan Green
    ("granite_hassan_green.jpg", "File:Mountain Green Granite (garnetiferous metanorthosite, Marcy Anorthosite, Mesoproterozoic, 1.155 Ga; Cold Springs Granite Quarry, near Jay, Adirondacks Mountains, New York State).jpg"),
    # Kashmir White
    ("granite_kashmir_white.jpg", "File:\"Rockville White Granite\" (porphyritic granite, Rockville Granite, late Paleoproterozoic, 1.73 to 1.78 Ga; quarry near Rockville, Minnesota, USA) 2 (25904916823).jpg"),
    # Steel Grey
    ("granite_steel_grey.jpg", "File:Polished granite surface.jpg"),
    # White Carrara / Statuario
    ("marble_statuario.jpg", "File:White Carrara Marble (Apuan Marble Formation, Tertiary metamorphism of Jurassic limestones; Carbonera Quarry, Tuscany, Italy) (14618707748).jpg"),
    # Makrana White / Statuarietto
    ("marble_makrana_white.jpg", "File:Statuarietto White Marble (Apuan Marble Formation, Tertiary metamorphism of Jurassic limestones; Carrara region, Italy) 4 (41081367304).jpg"),
    # Irish Green / Dharwad Green Marble
    ("marble_dharwad_green.jpg", "File:Irish Green Marble (Connemara Marble Formation, Neoproterozoic; Ordovician metamorphism; Galway, Ireland) 3 (33858247592).jpg"),
    # Baltic Brown / Rapakivi
    ("granite_jhansi_red.jpg", "File:\"Missouri Red Granite\" (Graniteville Granite, Mesoproterozoic, 1.317 Ga; St. Francois Mountains, Missouri, USA) (42215371191).jpg")
]

for local_name, wiki_title in files:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(wiki_title)}&prop=imageinfo&iiprop=url|size|extmetadata&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        pages = data.get('query', {}).get('pages', {})
        for pid, page in pages.items():
            if 'imageinfo' in page and len(page['imageinfo']) > 0:
                img_url = page['imageinfo'][0]['url']
                meta = page['imageinfo'][0].get('extmetadata', {})
                artist = meta.get('Artist', {}).get('value', 'James St. John / Wikimedia Commons')
                license_short = meta.get('LicenseShortName', {}).get('value', 'CC BY 2.0')
                print(f"Downloading {local_name} from {img_url}...")
                
                # Download with custom User-Agent
                img_req = urllib.request.Request(img_url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0'})
                img_data = urllib.request.urlopen(img_req).read()
                with open(f"static/img/materials/{local_name}", "wb") as f:
                    f.write(img_data)
                print(f"  Saved {local_name} ({len(img_data)} bytes). Artist: {artist}, License: {license_short}")
    except Exception as e:
        print(f"Error fetching {wiki_title}: {e}")
    time.sleep(1.5)
