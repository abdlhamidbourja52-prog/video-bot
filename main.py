import numpy as np
import imageio.v2 as imageio

W, H = 720, 1280
fps = 30
dur = 5
frames = []
for i in range(fps * dur):
    t = i / (fps * dur)
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:, :, 0] = int(20 + 60 * t)
    img[:, :, 1] = int(20 + 40 * (1-t))
    img[:, :, 2] = 120
    y = int(H * t)
    img[max(0,y-10):y+10, :] = [255, 200, 0]
    frames.append(img)

imageio.mimsave("video.mp4", frames, fps=fps)
print("done video.mp4")
