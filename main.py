import os, datetime, asyncio, numpy as np, imageio.v2 as imageio, requests, textwrap
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip
from groq import Groq
import edge_tts
import arabic_reshaper
from bidi.algorithm import get_display

topics = [
    ("قصص الأنبياء", "https://images.unsplash.com/photo-1509316785289-025f5b846b35?w=720&q=80"),
    ("قصص تاريخية", "https://images.unsplash.com/photo-1539768942893-daf53e448371?w=720&q=80"),
    ("معلومات ثقافية", "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=720&q=80"),
]
topic, img_url = topics[datetime.date.today().day % 3]

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
prompt = f"""
اكتب سكريبت Reels بالعربية الفصحى، موضوعه {topic}، 130 كلمة بالضبط.
مهم جدا: استعمل الرواية الإسلامية الصحيحة فقط من القرآن والسنة، لا تستعمل رواية التوراة.
مثال: في قصة الذبح، الولد هو إسماعيل وليس إسحاق.
ابدأ بـ: هل كنت تعلم...
في الأخير: تابعنا لتصلك القصة القادمة
بالفصحى فقط، بلا هاشتاغات، بلا نجوم، فقط النص
"""
chat = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": prompt}])
story = chat.choices[0].message.content
print(story)
open("script.txt","w",encoding="utf-8").write(story)

async def make_voice():
    comm = edge_tts.Communicate(story, "ar-SA-HamedNeural", rate="-10%", pitch="-10Hz")
    await comm.save("voice.mp3")
asyncio.run(make_voice())
audio = AudioFileClip("voice.mp3").with_volume_scaled(1.5)
dur = audio.duration

print("Downloading font and image...")
r = requests.get("https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Regular.ttf", timeout=20)
open("Amiri.ttf","wb").write(r.content)
try:
    r2 = requests.get(img_url, timeout=15)
    open("bg.jpg","wb").write(r2.content)
    bg_orig = Image.open("bg.jpg").convert("RGB").resize((900,1600))
except:
    bg_orig = Image.new("RGB", (900,1600), (10,10,60))

W, H = 720, 1280
fps = 30
sentences = [s.strip() for s in story.replace("!",".").replace("؟",".").split(".") if s.strip()]

font_title = ImageFont.truetype("Amiri.ttf", 48)
font_sub = ImageFont.truetype("Amiri.ttf", 58)
font_small = ImageFont.truetype("Amiri.ttf", 38)

def arabic(text):
    return get_display(arabic_reshaper.reshape(text))

frames = []
for i in range(int(fps*dur)):
    prog = i / (fps*dur)

    # --- الحركة: زوم + تحريك ---
    zoom = 1.0 + 0.25 * prog
    zw, zh = int(W * zoom), int(H * zoom)
    # تحريك من اليسار لليمين
    max_x = 900 - zw if 900 - zw > 0 else 0
    max_y = 1600 - zh if 1600 - zh > 0 else 0
    x = int(max_x * prog)
    y = int(max_y * (1-prog))
    img = bg_orig.crop((x, y, x+zw, y+zh)).resize((W,H))

    dark = Image.new("RGBA", (W,H), (0,0,0,140))
    img = Image.alpha_composite(img.convert("RGBA"), dark).convert("RGB")
    d = ImageDraw.Draw(img)

    d.rectangle([0,0,W,90], fill=(0,0,0))
    d.text((W//2, 45), "HIKAYAT  |  " + arabic(topic), fill=(255,200,0), anchor="mm", font=font_title)

    idx = min(int(prog * len(sentences)), len(sentences)-1)
    txt = sentences[idx]
    lines = textwrap.wrap(txt, width=28)
    yy = 950
    d.rectangle([30, 900, W-30, 1150], fill=(0,0,0))
    for line in lines[:3]:
        d.text((W//2, yy), arabic(line), fill=(255,255,255), anchor="mm", font=font_sub)
        yy += 65

    d.rectangle([0,H-15,W,H], fill=(50,50,50))
    d.rectangle([0,H-15,W*prog,H], fill=(255,200,0))
    frames.append(np.array(img))

imageio.mimsave("temp.mp4", frames, fps=fps)
video = VideoFileClip("temp.mp4")
final = video.with_audio(audio)
final.write_videofile("video.mp4", codec="libx264", audio_codec="aac")
print("done")
