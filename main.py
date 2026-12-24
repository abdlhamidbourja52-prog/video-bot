
import os
from gtts import gTTS
from moviepy.editor import AudioFileClip, ColorClip

text = "Bonjour, aujourd'hui je vais vous parler des agents IA."
tts = gTTS(text=text, lang='fr')
tts.save("audio.mp3")

audio = AudioFileClip("audio.mp3")
video = ColorClip(size=(1280, 720), color=(0, 0, 0), duration=audio.duration)
video = video.set_audio(audio)
video.write_videofile("video.mp4", fps=24)
print("Video cree !")
