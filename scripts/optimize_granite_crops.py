from PIL import Image

# 1. Process Black Galaxy to focus on the polished slab texture with golden flakes
im_galaxy = Image.open('static/img/materials/granite_black_galaxy.jpg')
w, h = im_galaxy.size
# Crop to the inner polished black slab avoiding floor and ceiling
# Slab is in the middle
crop_box = (int(w * 0.15), int(h * 0.22), int(w * 0.85), int(h * 0.78))
slab_cropped = im_galaxy.crop(crop_box)
slab_cropped.save('static/img/materials/granite_black_galaxy.jpg', quality=95)
print("Cropped granite_black_galaxy.jpg to slab surface:", slab_cropped.size)

# 2. Process Absolute Black to fill frame
im_abs = Image.open('static/img/materials/granite_absolute_black.jpg')
# Rotate or crop if needed
im_abs.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
im_abs.save('static/img/materials/granite_absolute_black.jpg', quality=95)
print("Processed granite_absolute_black.jpg:", im_abs.size)
