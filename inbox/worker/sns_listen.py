"""영상 속 말소리 -> 시간표가 붙은 글.  사용: python3 sns_listen.py video.mp4"""
import sys,subprocess
import numpy as np
from faster_whisper import WhisperModel
r=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True)
if not r.stdout: sys.exit("소리가 없는 영상입니다")
m=WhisperModel("small",device="cpu",compute_type="int8")
n=0
for s in m.transcribe(np.frombuffer(r.stdout,np.float32),language="ko",vad_filter=True)[0]:
    n+=1; print(f"{s.start:.1f}-{s.end:.1f} {s.text.strip()}")
if not n: print("말소리 없음")
