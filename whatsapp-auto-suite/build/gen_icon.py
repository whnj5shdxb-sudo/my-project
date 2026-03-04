from PIL import Image, ImageDraw, ImageFont
import os

out_dir = r"c:\Users\carti\Desktop\进行中\whatsapp-auto-miller\whatsapp-auto-suite\build"
os.makedirs(out_dir, exist_ok=True)

size = 1024
img = Image.new('RGBA', (size, size), (255, 255, 255, 255))
d = ImageDraw.Draw(img)

pad = 56
r = 160
x0, y0, x1, y1 = pad, pad, size - pad, size - pad

d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=24)

font_candidates = [
    r"C:\Windows\Fonts\timesbd.ttf",
    r"C:\Windows\Fonts\times.ttf",
    r"C:\Windows\Fonts\georgiab.ttf",
    r"C:\Windows\Fonts\georgia.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]

def load_font(path, px):
    try:
        return ImageFont.truetype(path, px)
    except Exception:
        return None

big_font = None
small_font = None
for p in font_candidates:
    big_font = load_font(p, 620)
    small_font = load_font(p, 110)
    if big_font and small_font:
        break

if big_font is None:
    big_font = ImageFont.load_default()
if small_font is None:
    small_font = ImageFont.load_default()

C = "C"
cb = d.textbbox((0, 0), C, font=big_font)
cw, ch = cb[2] - cb[0], cb[3] - cb[1]
cx = (size - cw) // 2
cy = int(size * 0.14)

d.text((cx, cy), C, font=big_font, fill=(0, 0, 0, 255))

word = "Cartier"
wb = d.textbbox((0, 0), word, font=small_font)
ww, wh = wb[2] - wb[0], wb[3] - wb[1]
wx = (size - ww) // 2
wy = int(size * 0.77)

d.text((wx, wy), word, font=small_font, fill=(0, 0, 0, 255))

png_path = os.path.join(out_dir, 'icon.png')
ico_path = os.path.join(out_dir, 'icon.ico')

img.save(png_path)
img.save(ico_path, sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])

print(png_path)
print(ico_path)
