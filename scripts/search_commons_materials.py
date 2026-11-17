import urllib.request
import urllib.parse
import json

queries = [
    ('Absolute Black', 'polished gabbro texture OR "black granite" texture'),
    ('Black Galaxy', '"Black galaxy" granite OR "Star Galaxy"'),
    ('Hassan Green', '"green granite" texture OR "Verde" granite'),
    ('Kashmir White', '"white granite" texture OR "granulite"'),
    ('Steel Grey', 'gray granite texture OR "grey granite"'),
    ('Jhansi Red', 'red granite texture OR "Rapakivi"'),
    ('Statuario Marble', 'Carrara marble texture OR "white marble" slab'),
    ('Calacatta Gold', 'marble texture veining slab'),
    ('Botticino Marble', 'beige marble texture OR Botticino'),
    ('Makrana White', 'white marble texture pure'),
    ('Plywood', 'plywood texture OR "plywood layers"'),
    ('MDF', 'fiberboard texture OR "MDF" board'),
    ('Laminate', 'laminate texture OR "formica"'),
    ('Glass Toughened', 'glass sheet texture OR "tempered glass"'),
    ('Cabinet Hinge', 'concealed hinge OR "cabinet hinge"'),
    ('Drawer Slides', '"drawer slide" OR "ball bearing slides"'),
    ('Profile Handle', '"cabinet handle" OR "drawer handle" metal'),
    ('Sanitary WC', 'toilet bowl fixture OR "wall hung toilet"'),
    ('Basin Mixer', '"mixer tap" OR "faucet" chrome')
]

for label, q in queries:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(q)}&srnamespace=6&srlimit=4&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'MaterialIQ-Bot/1.0'})
    try:
        res = urllib.request.urlopen(req)
        data = json.loads(res.read().decode('utf-8'))
        print(f"=== {label} ===")
        for item in data.get('query', {}).get('search', []):
            print("  ", item['title'])
    except Exception as e:
        print(f"Error {label}: {e}")
