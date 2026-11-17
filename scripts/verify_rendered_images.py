import urllib.request
import re

url = 'http://127.0.0.1:5000/materials/?category=Granite'
with urllib.request.urlopen(url) as response:
    html = response.read().decode('utf-8')

# Find img tags and their data
cards = re.findall(r'<div class="showroom-card".*?</div>\s*</div>\s*</div>', html, re.DOTALL)
print(f"Total showroom cards for Granite: {len(cards)}")

img_matches = re.findall(r'src="(/static/img/materials/[^"]+)"', html)
print("Unique image src found:")
for src in set(img_matches):
    print(" -", src)

# Also check table view
table_url = 'http://127.0.0.1:5000/materials/?view=table&category=Granite'
with urllib.request.urlopen(table_url) as response:
    table_html = response.read().decode('utf-8')

table_imgs = re.findall(r'src="(/static/img/materials/[^"]+)"', table_html)
print(f"Table view images found: {len(table_imgs)}")
for src in set(table_imgs):
    print(" - table src:", src)
