import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from moviepy import VideoFileClip, AudioFileClip

# --- القصة بالدارجة ---
story = "كان يا ما كان، في واحد المدينة بعيدة، كان واحد الشاب سميتو يوسف. كان عندو حلم كبير، ولكن الناس كاملين كانو كيضحكو عليه. يوسف ما استسلمش، خدم ليل ونهار، وفي الاخير نجح وولا معروف. العبرة، عمرك ما تستسلم للحلم ديالك."

# --- 1. صايب الصوت ---
tts = gTTS(text=story, lang="ar", slow=False)
tts.save("voice.mp3")
audio = AudioFileClip("voice.mp3")
dur = audio.duration
print("Audio duration:", dur)

# --- 2. صايب الفيديو على قد الصوت ---
W, H = 720, 1280
fps = 30
colors = [(10,10,60),(180,30,30),(30,150,80),(220,150,0),(100,0,150)]
titles = ["START","PROBLEM","TRY","WIN","FOLLOW"]
try:
    font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 50)
except:
    font_big = ImageFont.load_default()
    font_small = font_big

total_frames = int(fps * dur)
frames = []
for i in range(total_frames):
    ci = min(int(i / total_frames * 5), 4)
    col = colors[ci]
    img = Image.new("RGB", (W,H), col)
    d = ImageDraw.Draw(img)
    r = 180 + int(30*np.sin(i/5))
    d.ellipse([W//2-r, 500-r, W//2+r, 500+r], fill=(255,255,255))
    d.ellipse([W//2-r+50, 500-r+50, W//2+r-50, 500+r-50], fill=col)
    d.text((W//2, 950), titles[ci], fill=(255,255,255), anchor="mm", font=font_big)
    d.text((W//2, 1100), "HIKAYAT", fill=(255,255,255), anchor="mm", font=font_small)
    frames.append(np.array(img))

imageio.mimsave("temp.mp4", frames, fps=fps)

# --- 3. لصق الصوت مع الفيديو ---
video = VideoFileClip("temp.mp4")
final = video.with_audio(audio)
final.write_videofile("video.mp4", codec="libx264", audio_codec="aac")
print("done video.mp4")
