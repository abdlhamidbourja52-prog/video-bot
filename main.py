import os, datetime, asyncio, numpy as np, imageio.v2 as imageio
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip
from groq import Groq
import edge_tts

# 1. اختيار موضوع اليوم
topics = ["قصص الأنبياء", "قصص تاريخية", "معلومات ثقافية"]
topic = topics[datetime.date.today().day % 3]

# 2. Groq كيكتب القصة بالفصحى - 60 ثانية
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
prompt = f"""
اكتب سكريبت Reels باللغة العربية الفصحى، موضوعه {topic}، لمدة 60 ثانية فقط (حوالي 160 كلمة).
ابدأ بـ: هل كنت تعلم...
في الأخير: تابعنا لتصلك القصة القادمة
بالفصحى فقط، بلا هاشتاغات، بلا نجوم، فقط النص الذي سيقال
"""
chat = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role": "user", "content": prompt}])
story = chat.choices[0].message.content
print(story)
open("script.txt","w",encoding="utf-8").write(story)

# 3. الصوت - فصحى، عميق، بطيء
async def make_voice():
    comm = edge_tts.Communicate(story, "ar-SA-HamedNeural", rate="-10%", pitch="-10Hz")
    await comm.save("voice.mp3")

asyncio.run(make_voice())
audio = AudioFileClip("voice.mp3").with_volume_scaled(1.5)
dur = audio.duration

# 4. الفيديو - 720x1280 ديال Reels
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

frames = []
for i in range(int(fps*dur)):
    ci = min(int(i / (fps*dur) * 5), 4)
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
video = VideoFileClip("temp.mp4")
final = video.with_audio(audio)
final.write_videofile("video.mp4", codec="libx264", audio_codec="aac")
print("done")
