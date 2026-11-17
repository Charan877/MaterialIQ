import urllib.request
import urllib.parse
import json
import time

targets = [
    # Marble
    ("marble_calacatta_gold.jpg", "File:White marble slab.jpg"),
    ("marble_botticino_classico.jpg", "File:Beige marble slab.jpg"),
    ("marble_makrana_white.jpg", "File:Makrana marble slab.jpg"),
    # Plywood
    ("plywood_centuryply_club_prime.jpg", "File:Plywood edge.jpg"),
    ("plywood_greenply_710.jpg", "File:Plywood layers.jpg"),
    ("plywood_calibrated_hardwood.jpg", "File:Birch plywood edge.jpg"),
    # MDF
    ("mdf_action_tesa_hdhmr.jpg", "File:MDF texture.jpg"),
    ("mdf_greenpanel_exterior_hmr.jpg", "File:Medium-density fibreboard.jpg"),
    # Tiles
    ("tiles_kajaria_double_charge.jpg", "File:Ceramic floor tiles.jpg"),
    ("tiles_kajaria_eternity_gvt.jpg", "File:Porcelain tile texture.jpg"),
    ("tiles_somany_duragres.jpg", "File:Porcelain stoneware tile.jpg"),
    # Hardware
    ("hardware_hettich_sensys.jpg", "File:Concealed cabinet hinge.jpg"),
    ("hardware_ebco_drawer_slides.jpg", "File:Drawer slides.jpg"),
    ("hardware_profile_handle.jpg", "File:Cabinet handle metal.jpg"),
    # Sanitaryware
    ("sanitary_jaquar_kubix_wc.jpg", "File:Modern ceramic toilet.jpg"),
    ("sanitary_kohler_modernlife.jpg", "File:White ceramic WC.jpg"),
    ("sanitary_jaquar_basin_mixer.jpg", "File:Single lever basin mixer.jpg"),
    # Paint
    ("paint_asian_paints_royale.jpg", "File:Paint swatch texture.jpg")
]

print("Searching and testing target files...")
for fname, title in targets:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(title)}&prop=imageinfo&iiprop=url|size|extmetadata&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        pages = data.get('query', {}).get('pages', {})
        found = False
        for pid, page in pages.items():
            if 'imageinfo' in page and len(page['imageinfo']) > 0:
                img_url = page['imageinfo'][0]['url']
                meta = page['imageinfo'][0].get('extmetadata', {})
                artist = meta.get('Artist', {}).get('value', 'Wikimedia Commons')
                lic = meta.get('LicenseShortName', {}).get('value', 'Creative Commons')
                print(f"FOUND {fname}: {img_url} ({lic})")
                found = True
        if not found:
            print(f"NOT FOUND: {title}")
    except Exception as e:
        print(f"Error {title}: {e}")
    time.sleep(1.2)
