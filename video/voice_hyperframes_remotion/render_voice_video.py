import asyncio, subprocess, wave, struct, math
from pathlib import Path
import edge_tts
from faster_whisper import WhisperModel
OUT=Path("output"); OUT.mkdir(exist_ok=True)
async def say(text,voice,path,rate="+0%"):
    await edge_tts.Communicate(text,voice,rate=rate).save(str(path))
async def main():
    await say("In a quiet forest, Milo noticed his friend Luna struggling with a heavy basket. He smiled and asked, May I help you? Kindness starts with one small action.","en-US-AnaNeural",OUT/"narration_en.mp3","-5%")
    await say("നന്ദി, മിലോ! നീ വളരെ നല്ല സുഹൃത്താണ്.","ml-IN-SobhanaNeural",OUT/"dialogue_ml.mp3")
    await say("Milo shared the berries, and the whole forest felt a little brighter.","en-US-AnaNeural",OUT/"ending_en.mp3","-3%")
asyncio.run(main())
def run(cmd): subprocess.run(cmd,check=True)
def fit(src,dst,duration):
    run(["ffmpeg","-y","-i",str(src),"-af","apad,atrim=0:"+str(duration),"-ar","44100","-ac","2",str(dst)])
for src,dst,dur in [("narration_en.mp3","seg1.wav",11.5),("dialogue_ml.mp3","seg2.wav",3.0),("ending_en.mp3","seg3.wav",5.5)]:
    run(["ffmpeg","-y","-i",str(OUT/src),"-t",str(dur),"-ar","44100","-ac","2",str(OUT/"tmp.wav")])
    fit(OUT/"tmp.wav",OUT/dst,dur)
(OUT/"voice_list.txt").write_text("file 'seg1.wav'\nfile 'seg2.wav'\nfile 'seg3.wav'\n",encoding="utf-8")
run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(OUT/"voice_list.txt"),"-c:a","pcm_s16le",str(OUT/"voice.wav")])
# Whisper checks each known language segment separately; timestamps are shifted into the 20s master timeline.
model=WhisperModel("base",device="cpu",compute_type="int8")
subs=[]; offset=0.0
for filename,lang,duration in [("seg1.wav","en",11.5),("seg2.wav","ml",3.0),("seg3.wav","en",5.5)]:
    segments,_=model.transcribe(str(OUT/filename),language=lang,beam_size=3,vad_filter=True)
    for s in segments: subs.append((offset+s.start,offset+s.end,s.text.strip()))
    offset += duration
def stamp(sec):
    ms=round(sec*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return "%02d:%02d:%02d,%03d"%(h,m,s,ms)
with open(OUT/"captions.srt","w",encoding="utf-8") as f:
    for i,(a,b,txt) in enumerate(subs,1):
        f.write(str(i)+"\n"+stamp(a)+" --> "+stamp(b)+"\n"+txt+"\n\n")
# Original gentle instrumental bed, no stock audio.
sr=44100
with wave.open(str(OUT/"ambience.wav"),"wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); buf=[]
    for n in range(sr*20):
        t=n/sr; v=.018*math.sin(2*math.pi*196*t)+.012*math.sin(2*math.pi*246.94*t)+.009*math.sin(2*math.pi*293.66*t)
        buf.append(struct.pack("<hh",int(v*32767),int(v*.94*32767)))
        if len(buf)>=4096: wf.writeframes(b"".join(buf)); buf=[]
    if buf: wf.writeframes(b"".join(buf))
print("VOICE_AND_WHISPER_COMPLETE")
