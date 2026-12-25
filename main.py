import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
fps = 30
frames = []
colors = [(10,10,60),(180,30,30),(30,150,80),(220,150,0),(100,0,150)]
titles = ["START","PROBLEM","TRY","WIN","FOLLOW"]

try:
    font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 50)
except:
    font_big = ImageFont.load_default()
    font_small = font_big

for ci, col in enumerate(colors):
    for i in range(fps*2):
        img = Image.new("RGB", (W,H), col)
        d = ImageDraw.Draw(img)
        # دائرة كتكبر وتصغر
        r = 180 + int(30*np.sin(i/5))
        d.ellipse([W//2-r, 500-r, W//2+r, 500+r], fill=(255,255,255))
        d.ellipse([W//2-r+50, 500-r+50, W//2+r-50, 500+r-50], fill=col)
        d.text((W//2, 950), titles[ci], fill=(255,255,255), anchor="mm", font=font_big)
        d.text((W//2, 1100), "HIKAYAT", fill=(255,255,255), anchor="mm", font=font_small)
        frames.append(np.array(img))

imageio.mimsave("video.mp4", frames, fps=fps)
print("done video.mp4")
