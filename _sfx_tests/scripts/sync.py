# Silent analysis only: loudest audio moment vs biggest brightness jump in the picture.
import subprocess, sys, numpy as np
for f in sys.argv[1:]:
    pcm = subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","10000","-f","s16le","-"],capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(float); w = a[:len(a)//1000*1000].reshape(-1,1000)   # 0.1 s windows
    rms = 20*np.log10(np.sqrt((w**2).mean(1))/32768+1e-9)
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-an","-vf","scale=64:36,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1,64*36).astype(float).mean(1)
    fps = 24.0; jump = np.diff(fr)
    print(f"{f}: audio peak {rms.argmax()*0.1:.1f}s ({rms.max():.1f} dB, mean {rms.mean():.1f}) | brightest frame {fr.argmax()/fps:.2f}s | biggest brightness jump {(jump.argmax()+1)/fps:.2f}s")
