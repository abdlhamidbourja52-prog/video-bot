import os, datetime, asyncio, numpy as np, imageio.v2 as imageio, requests, textwrap, urllib.parse
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip
from groq import Groq
import edge_tts
import arabic_reshaper
from bidi.algorithm import get_display

def ar(t):
    return get_display(arabic_reshaper.reshape(t))

# 3 أنواع كيتبدلو كل نهار
CATEGORIES = {
    "قصص الأنبياء": [
        "يوسف عليه السلام وهو صغير في البئر",
        "موسى عليه السلام يشق البحر بعصاه",
        "يونس عليه السلام داخل بطن الحوت الكبير",
        "نوح عليه السلام يبني السفينة الكبيرة",
        "سليمان عليه السلام يتكلم مع النملة",
        "أيوب عليه السلام صابر على المرض 18 عام",
        "أصحاب الكهف نائمون 309 عام",
        "داود الصغير يواجه العملاق جالوت",
        "هاجر تبحث عن الماء في الصحراء",
        "إبراهيم عليه السلام في النار",
    ],
    "قصص تاريخية": [
        "سقوط الأندلس - كيف ضاعت حضارة 800 عام في يوم واحد",
        "الحرب العالمية الثانية - القصة الحقيقية اللي ما كيقولوهاش ليك",
        "بناء الأهرامات - كيفاش بناوها بلا آلات",
        "الدولة العثمانية - كيفاش بدات من خيمة صغيرة وولات إمبراطورية",
        "سقوط بغداد على يد المغول - اليوم الأسود في التاريخ",
        "السلطان عبد الحميد - السلطان اللي رفض يبيع فلسطين",
        "طارق بن زياد - كيفاش حرق السفن وقال البحر من ورائكم",
        "معركة عين جالوت - كيفاش وقفو المغول",
        "قصة مدينة أتلانتس الضائعة - واش كانت حقيقية",
        "القراصنة الحقيقيون - ماشي بحال الأفلام",
    ],
    "جسم الإنسان": [
        "قلبك - علاش كيدق 100 ألف مرة فالنهار بلا ما يعيا",
        "عقلك - واش بصح كنستعملو غير 10% من العقل",
        "النوم - شنو كيوقع ليك فجسمك ملي كتنعس",
        "المعدة - علاش ما كتاكلش راسها وخا فيها الحمض",
        "العين - كيفاش كتشوف الألوان وعلاش كتشوف فالظلام",
        "الدم - كيفاش كيدور فجسمك كامل ف 60 ثانية",
        "العظام - علاش العظم أقوى من الحديد",
        "الذاكرة - علاش كتنسى و فين كتمشي الذكريات",
        "المناعة - الجيش اللي كيحميك وانت ما عارفش",
        "الأحلام - علاش كنحلمو وشنو كيعني الحلم اللي كيتعاود",
    ]
}

# كل نهار نوع مختلف
cats = list(CATEGORIES.keys())
today = datetime.date.today()
cat = cats[today.day % 3]
stories = CATEGORIES[cat]
title = stories[today.day % len(stories)]

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

if cat == "جسم الإنسان":
    prompt = f"""
    اكتب معلومة مشوقة عن {title} بالعربية الفصحى، 200 كلمة.
    احكيها بالتفاصيل كاملة:
    - ابدأ بسؤال يخلع: تخيل أن...
    - شنو كيوقع بالضبط داخل جسمك؟ شرح خطوة بخطوة
    - عطيني أرقام وحقائق غريبة
    - شنو كيوقع إلا وقع خلل صغير
    - في الأخير: نصيحة تحافظ بها على صحتك
    بالفصحى فقط، بلا هاشتاغات، فقط النص
    """
else:
    prompt = f"""
    اكتب قصة {title} كاملة ومفصلة جدا بالعربية الفصحى، 200 كلمة.
    احكيها بحال فيلم، مشهد بمشهد بالتفاصيل: فين، فوقاش، شكون، شنو قالو بيناتهم، شنو وقع خطوة بخطوة.
    استعمل الرواية الإسلامية الصحيحة فقط إلا كانت قصة نبي.
    ابدأ بـ: تخيل أنك تعيش في زمن...
    في الأخير: شنو تعلمتي؟ كتبها في التعليقات
    بالفصحى فقط، بلا هاشتاغات، فقط النص
    """

chat = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": prompt}])
story = chat.choices[0].message.content
print("CAT:", cat, "TITLE:", title)
print(story)

async def make_voice():
    comm = edge_tts.Communicate(story, "ar-SA-HamedNeural", rate="-5%", pitch="-10Hz")
    await comm.save("voice.mp3")
asyncio.run(make_voice())
audio = AudioFileClip("voice.mp3").with_volume_scaled(1.5)
dur = audio.duration

r = requests.get("https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Regular.ttf", timeout=20)
open("Amiri.ttf","wb").write(r.content)

# تصاور بالذكاء الاصطناعي على حساب النوع
if cat == "جسم الإنسان":
    style = "3D medical animation, human body, detailed anatomy, cinematic, beautiful colors"
else:
    style = "Islamic story illustration, cinematic, detailed characters, dramatic lighting, 3D animated style like Pixar"

scenes_en = [
    f"{style}, {title}, wide scene",
    f"{style}, {title}, close up, dramatic",
    f"{style}, {title}, action moment",
    f"{style}, {title}, emotional face",
    f"{style}, {title}, beautiful ending",
]
bgs = []
for s in scenes_en:
    try:
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(s)}?width=720&height=1280&nologo=true&seed={today.day}"
        rr = requests.get(url, timeout=40)
        open("tmp.jpg","wb").write(rr.content)
        bgs.append(Image.open("tmp.jpg").convert("RGB").resize((900,1600)))
    except:
        pass
if not bgs:
    bgs = [Image.new("RGB", (900,1600), (10,10,60))]

W, H = 720, 1280
fps = 30
sentences = [s.strip() for s in story.replace("!",".").replace("؟",".").split(".") if s.strip()]
font_title = ImageFont.truetype("Amiri.ttf", 44, layout_engine=ImageFont.Layout.BASIC)
font_sub = ImageFont.truetype("Amiri.ttf", 54, layout_engine=ImageFont.Layout.BASIC)

frames = []
for i in range(int(fps*dur)):
    prog = i / (fps*dur)
    idx = min(int(prog * len(sentences)), len(sentences)-1)
    scene_idx = idx % len(bgs)
    bg_orig = bgs[scene_idx]
    local = (prog * len(sentences)) % 1.0
    zoom = 1.0 + 0.35 * local
    zw, zh = int(W * zoom), int(H * zoom)
    max_x = 900 - zw if 900 - zw > 0 else 0
    max_y = 1600 - zh if 1600 - zh > 0 else 0
    x = int(max_x * local) if scene_idx % 2 == 0 else int(max_x * (1-local))
    y = int(max_y * (1-local))
    img = bg_orig.crop((x, y, x+zw, y+zh)).resize((W,H))
    dark = Image.new("RGBA", (W,H), (0,0,0,120))
    img = Image.alpha_composite(img.convert("RGBA"), dark).convert("RGB")
    d = ImageDraw.Draw(img)
    d.rectangle([0,0,W,85], fill=(0,0,0))
    d.text((W//2, 42), ar(f"HIKAYAT  |  {cat}"), fill=(255,200,0), anchor="mm", font=font_title)
    txt = sentences[idx]
    lines = textwrap.wrap(txt, width=28)
    yy = 950
    d.rectangle([30, 900, W-30, 1180], fill=(0,0,0))
    for line in lines[:3]:
        d.text((W//2, yy), ar(line), fill=(255,255,255), anchor="mm", font=font_sub)
        yy += 62
    d.rectangle([0,H-15,W,H], fill=(50,50,50))
    d.rectangle([0,H-15,W*prog,H], fill=(255,200,0))
    frames.append(np.array(img))

imageio.mimsave("temp.mp4", frames, fps=fps)
video = VideoFileClip("temp.mp4")
final = video.with_audio(audio)
final.write_videofile("video.mp4", codec="libx264", audio_codec="aac")
print("done")
