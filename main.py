 import os, datetime, asyncio, numpy as np, imageio.v2 as imageio, requests, textwrap, urllib.parse, time
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip
from groq import Groq
import edge_tts
import arabic_reshaper
from bidi.algorithm import get_display

def ar(t):
    return get_display(arabic_reshaper.reshape(t))

CATEGORIES = {
    "قصص الأنبياء": ["يوسف عليه السلام وهو صغير في البئر", "موسى عليه السلام يشق البحر بعصاه", "يونس عليه السلام داخل بطن الحوت", "نوح عليه السلام يبني السفينة", "سليمان عليه السلام يتكلم مع النملة", "أيوب عليه السلام صابر على المرض", "أصحاب الكهف نائمون 309 عام", "داود الصغير يواجه العملاق جالوت", "هاجر تبحث عن الماء في الصحراء", "إبراهيم عليه السلام في النار"],
    "قصص تاريخية": ["سقوط الأندلس - كيف ضاعت حضارة 800 عام", "بناء الأهرامات - كيفاش بناوها بلا آلات", "الدولة العثمانية - كيفاش بدات من خيمة", "سقوط بغداد على يد المغول", "طارق بن زياد - حرق السفن", "معركة عين جالوت - كيفاش وقفو المغول", "القراصنة الحقيقيون - ماشي بحال الأفلام", "سقوط الدولة الرومانية", "قصة مدينة أتلانتس الضائعة", "الحرب العالمية الثانية"],
    "جسم الإنسان": ["قلبك - علاش كيدق 100 ألف مرة فالنهار", "عقلك - واش بصح كنستعملو غير 10%", "النوم - شنو كيوقع ليك ملي كتنعس", "المعدة - علاش ما كتاكلش راسها", "العين - كيفاش كتشوف الألوان", "الدم - كيفاش كيدور فجسمك كامل", "العظام - علاش العظم أقوى من الحديد", "الذاكرة - علاش كتنسى", "المناعة - الجيش اللي كيحميك", "الأحلام - علاش كنحلمو"],
}
cats = list(CATEGORIES.keys())
today = datetime.date.today()
cat = cats[today.day % 3]
title = CATEGORIES[cat][today.day % len(CATEGORIES[cat])]

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
if cat == "جسم الإنسان":
    prompt = f"اكتب معلومة مشوقة عن {title} بالعربية الفصحى، 200 كلمة، بالتفاصيل والأرقام، ابدأ بـ تخيل أن...، بالفصحى فقط، بلا هاشتاغات، فقط النص"
else:
    prompt = f"اكتب قصة {title} كاملة ومفصلة جدا بالعربية الفصحى، 200 كلمة، مشهد بمشهد بالتفاصيل، فين، فوقاش، شكون، شنو قالو، استعمل الرواية الإسلامية فقط، ابدأ بـ تخيل أنك تعيش في زمن...، في الأخير: شنو تعلمتي؟ كتبها في التعليقات، بالفصحى فقط، فقط النص"

story = ""
for attempt in range(3):
    try:
        chat = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": prompt}])
        story = (chat.choices[0].message.content or "").strip()
        if len(story) > 100:
            break
        print(f"Groq رجع قصة قصيرة/خاوية، كنعاود {attempt+1}")
    except Exception as e:
        print(f"Groq error: {e}")
        time.sleep(3)

if len(story) < 100:
    print("Groq ما خدمش، غادي نستعمل القصة الاحتياطية")
    if cat == "جسم الإنسان":
        story = f"تخيل أنك تعيش داخل جسمك. اليوم غادي نهضرو على {title}. جسم الإنسان معجزة حقيقية، فيه ملايين الخلايا كتخدم ليل ونهار باش تبقى عايش. كل عضو عندو دور مهم، وإلا وقف عضو واحد صغير، الجسم كامل كيتأثر. العلماء لحد اليوم مازال كيكتشفو أسرار جديدة فجسم الإنسان. وانت، شنو أكثر حاجة كتعجبك فجسمك؟ كتبها في التعليقات."
    else:
        story = f"تخيل أنك تعيش في زمن {title}. هادي قصة حقيقية وقعت شحال هادي، وفيها دروس كثيرة. الناس في داك الزمن عاشو أحداث كبيرة، وتحديات صعبة، ولكن تعلمو منها الكثير. القصة ديال اليوم كتعلمنا الصبر والقوة والإيمان. شنو تعلمتي من هاد القصة؟ كتبها في التعليقات."

print("CAT:", cat, "TITLE:", title)
print("STORY LEN:", len(story))
print(story)

async def make_voice():
    comm = edge_tts.Communicate(story, "ar-SA-HamedNeural", rate="-5%", pitch="-10Hz")
    await comm.save("voice.mp3")
asyncio.run(make_voice())
audio = AudioFileClip("voice.mp3").with_volume_scaled(1.5)
dur = audio.duration

r = requests.get("https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Regular.ttf", timeout=20)
open("Amiri.ttf","wb").write(r.content)

if cat == "جسم الإنسان":
    style = "3D medical animation, human body, detailed anatomy, cinematic"
else:
    style = "Islamic story illustration, cinematic, detailed characters, 3D animated style like Pixar"

scenes_en = [
    f"{style}, {title}, wide scene",
    f"{style}, {title}, close up dramatic",
    f"{style}, {title}, action moment",
]
fallback_urls = [
    "https://images.unsplash.com/photo-1519791883288-dc8bd696e667?w=720&q=80",
    "https://images.unsplash.com/photo-1509316785289-025f5b846b35?w=720&q=80",
    "https://images.unsplash.com/photo-1539768942893-daf53e448371?w=720&q=80",
]

bgs = []
for i, s in enumerate(scenes_en):
    time.sleep(3)
    ok = False
    for attempt in range(2):
        try:
            url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(s)}?width=720&height=1280&nologo=true&seed={today.day}{i}"
            rr = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
            if rr.status_code == 200 and len(rr.content) > 10000:
                open("tmp.jpg","wb").write(rr.content)
                bgs.append(Image.open("tmp.jpg").convert("RGB").resize((900,1600)))
                ok = True
                print(f"image {i} ok")
                break
            else:
                print(f"image {i} fail {rr.status_code}, retry...")
                time.sleep(5)
        except Exception as e:
            print(f"image {i} error {e}, retry...")
            time.sleep(5)
    if not ok:
        print(f"image {i} fallback to Unsplash")
        try:
            rr = requests.get(fallback_urls[i], timeout=15)
            open("tmp.jpg","wb").write(rr.content)
            bgs.append(Image.open("tmp.jpg").convert("RGB").resize((900,1600)))
        except:
            pass

if not bgs:
    bgs = [Image.new("RGB", (
