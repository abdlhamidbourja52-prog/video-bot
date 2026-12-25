import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw

W, H = 720, 1280
fps = 30
frames = []
# 5 مشاهد، كل مشهد 2 ثواني، كل مشهد لون مختلف
colors = [(10,10,60),(180,30,30),(30,150,80),(220,150,0),(100,0,150)]
titles = ["1 - START","2 - PROBLEM","3 - TRY","4 - WIN","5 - FOLLOW"]

for ci, col in enumerate(colors):
    for i in range(fps*2):
        img = Image.new("RGB", (W,H), col)
        d = ImageDraw.Draw(img)
        # دائرة كبيرة فالوسط
        d.ellipse([210, 400, 510, 700], fill=(255,255,255))
        d.ellipse([260, 450, 460, 650], fill=col)
        d.text((W//2, 900), titles[ci], fill=(255,255,255), anchor="mm")
        d.text((W//2, 1000), "HIKAYAT", fill=(255,255,255), anchor="mm")
        frames.append(np.array(img))

imageio.mimsave("video.mp4", frames, fps=fps)
print("done video.mp4")
