import os, datetime
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

topics = ["قصص الأنبياء", "قصص تاريخية", "معلومات ثقافية"]
topic = topics[datetime.date.today().day % 3]

prompt = f"""
كتب سكريبت Reels انستغرام بالدارجة المغربية، موضوعه {topic}، لمدة 35 ثانية فقط (حوالي 90 كلمة).
أول جملة Hook قوية جدا: "واش كنتي عارف..."
في اللخر: "دير Follow باش توصلك القصة الجاية، وبارطاجيها مع صاحبك"
عطيني 5 هاشتاغات في اللخر
غير الدارجة، بلا فصحى
"""

chat = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}]
)

script = chat.choices[0].message.content
print(script)
with open("script.txt", "w", encoding="utf-8") as f:
    f.write(script)
