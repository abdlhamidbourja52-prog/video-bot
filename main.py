import asyncio, numpy as np, imageio.v2 as imageio
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip
import edge_tts

# كتب القصة بالدارجة، جمل قصيرة وحماسية بحال الريل
story = "واش فراسك! اكبر صالة فالمغرب! اكثر من عشرة الاف متر مربع! فيها جوج بيسينات! فيها باسكيط! فيها كورة! فيها بادل! فيها كلشي فبلاصة وحدة! هادي ماشي صالة عادية! هادي هي بيغ رامي بريميوم! واش واجد؟"

async def make_voice():
    # Jamal مغربي، +15% سرعة باش يولي حماسي، +10Hz باش يولي نقي وواضح
    comm = edge_tts.Communicate(story, "ar-MA-JamalNeural", rate="+15%", pitch="+10Hz")
    await comm.save("voice.mp3")

asyncio.run(make_voice())
audio = AudioFileClip("voice.mp3").with_volume_scaled(1.5) # نعليو الصوت
dur = audio.duration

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
