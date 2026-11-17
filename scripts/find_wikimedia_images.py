import urllib.request
import urllib.parse
import json
import time

searches = [
    ("granite_absolute_black", "black granite polished slab texture"),
    ("granite_black_galaxy", "black galaxy granite slab"),
    ("granite_hassan_green", "green granite polished texture"),
    ("granite_kashmir_white", "white granite polished slab texture"),
    ("granite_steel_grey", "grey granite polished slab texture"),
    ("granite_tan_brown", "brown granite polished slab texture"),
    ("granite_jhansi_red", "red granite polished slab texture"),
    ("marble_statuario", "white marble slab texture Carrara"),
    ("marble_calacatta_gold", "white marble gold veining slab texture"),
    ("marble_makrana_white", "white marble texture polished"),
    ("marble_botticino_classico", "beige marble slab texture"),
    ("quartz_engineered_slab", "engineered quartz stone slab texture"),
    ("tiles_vitrified_floor", "vitrified tile surface texture"),
    ("tiles_ceramic_wall", "ceramic tile surface texture"),
    ("tiles_somany_duragres", "porcelain tile texture floor"),
    ("plywood_veneer_layers", "plywood cross section layers edge"),
    ("plywood_marine_sheet", "plywood sheet surface wood grain"),
    ("mdf_fiberboard", "MDF fibreboard surface texture"),
    ("laminate_decorative", "decorative laminate texture surface"),
    ("glass_toughened", "tempered glass sheet pane"),
    ("hardware_concealed_hinge", "concealed cabinet hinge metal"),
    ("hardware_drawer_slides", "telescopic ball bearing drawer slides"),
    ("hardware_profile_handle", "aluminum cabinet handle pull"),
    ("sanitary_wall_hung_wc", "ceramic wall hung toilet bowl"),
    ("sanitary_basin_mixer", "chrome single lever basin mixer tap faucet")
]

results = {}

for key, q in searches:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(q)}&srnamespace=6&srlimit=5&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Architecture/1.0 (contact: support@materialiq.local)'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        items = data.get('query', {}).get('search', [])
        results[key] = [item['title'] for item in items]
        print(f"Found {len(items)} for {key}:")
        for it in items[:3]:
            print(f"   {it['title']}")
    except Exception as e:
        print(f"Error {key}: {e}")
    time.sleep(1.2)

with open('data/wikimedia_search_results.json', 'w') as f:
    json.dump(results, f, indent=2)
print("Saved to data/wikimedia_search_results.json")
