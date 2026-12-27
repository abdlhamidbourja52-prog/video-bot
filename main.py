import os, datetime, asyncio, numpy as np, imageio.v2 as imageio, requests
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip
from groq import Groq
import edge_tts
import arabic_reshaper
from bidi.algorithm import get_display

# 1. اختيار موضوع اليوم + تصويرة ديالو
topics = [
    ("قصص الأنبياء", "https://images.unsplash.com/photo-1509316785289-025f5b846b35?w=720&q=80"),
    ("قصص تاريخية", "https://images.unsplash.com/photo-1539768942893-daf53e448371?w=720&q=80"),
    ("معلومات ثقافية", "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=720&q=80"),
]
topic, img_url = topics[datetime.date.today().day % 3]

# 2. Groq كيكتب القصة - قصيرة 130 كلمة باش تولي 60 ثانية
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
prompt = f"""
اكتب سكريبت Reels بالعربية الفصحى، موضوعه {topic}، 130 كلمة بالضبط، لا أكثر.
ابدأ بـ: هل كنت تعلم...
في الأخير: تابعنا لتصلك القصة القادمة
بالفصحى فقط، بلا هاشتاغات، بلا نجوم، فقط النص
"""
chat = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": prompt}])
story = chat.choices[0].message.content
print(story)
open("script.txt","w",encoding="utf-8").write(story)

# 3. الصوت
async def make_voice():
    comm = edge_tts.Communicate(story, "ar-SA-HamedNeural", rate="-10%", pitch="-10Hz")
    await comm.save("voice.mp3")
asyncio.run(make_voice())
audio = AudioFileClip("voice.mp3").with_volume_scaled(1.5)
dur = audio.duration

# 4. تحميل التصويرة
try:
    r = requests.get(img_url, timeout=15)
    open("bg.jpg","wb").write(r.content)
    bg = Image.open("bg.jpg").convert("RGB").resize((720,1280))
except:
    bg = Image.new("RGB", (720,1280), (10,10,60))

# 5. الفيديو بالتفاصيل
W, H = 720, 1280
fps = 30

# تقسيم القصة لجمل باش تبان كترجمة
sentences = [s.strip() for s in story.replace("!",".").replace("؟",".").split(".") if s.strip()]
print(f"الجمل: {len(sentences)}")

try:
    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 55)
    font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
except:
    font_title = ImageFont.load_default()
    font_sub = font_title
    font_small = font_title

def arabic(text):
    try:
        return get_display(arabic_reshaper.reshape(text))
    except:
        return text

frames = []
for i in range(int(fps*dur)):
    img = bg.copy()
    # تعتيم باش يبان النص
    dark = Image.new("RGBA", (W,H), (0,0,0,140))
    img = Image.alpha_composite(img.convert("RGBA"), dark).convert("RGB")
    d = ImageDraw.Draw(img)

    # العنوان الفوق
    d.rectangle([0,0,W,90], fill=(0,0,0))
    d.text((W//2, 45), "HIKAYAT  |  " + arabic(topic), fill=(255,200,0), anchor="mm", font=font_small)

    # الجملة الحالية
    idx = min(int(i / (fps*dur) * len(sentences)), len(sentences)-1)
    txt = sentences[idx]
    # تقسيم السطر إلا كان طويل
    if len(txt) > 35:
        mid = txt.find(" ", len(txt)//2)
        line1 = txt[:mid] if mid!=-1 else txt
        line2 = txt[mid:] if mid!=-1 else ""
        d.text((W//2, 1050), arabic(line1), fill=(255,255,255), anchor="mm", font=font_sub, stroke_width=2, stroke_fill=(0,0,0))
        d.text((W//2, 1110), arabic(line2), fill=(255,255,255), anchor="mm", font=font_sub, stroke_width=2, stroke_fill=(0,0,0))
    else:
        d.text((W//2, 1080), arabic(txt), fill=(255,255,255), anchor="mm", font=font_sub, stroke_width=2, stroke_fill=(0,0,0))

    # شريط التقدم
    prog = i / (fps*dur)
    d.rectangle([0,H-15,W,H], fill=(50,50,50))
    d.rectangle([0,H-15,W*prog,H], fill=(255,200,0))

    frames.append(np.array(img))

imageio.mimsave("temp.mp4", frames, fps=fps)
video = VideoFileClip("temp.mp4")
final = video.with_audio(audio)
final.write_videofile("video.mp4", codec="libx264", audio_codec="aac")
print("done")
