"""Join the S22-S24 review videos (raid, letter, council; one beat each, narration already laid in by encode_review.py)
in story order -> renders/Saraighat_v2_S22-S24_720p.mp4"""
import os
import subprocess

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
os.chdir(R)
parts = ["v2_raid_review_720p.mp4", "v2_letter_review_720p.mp4", "v2_council_review_720p.mp4"]
os.makedirs("seg_tmp", exist_ok=True)
lst = []
for i, p in enumerate(parts):
    out = f"seg_tmp/s22_24_{i}.mp4"            # re-encode each to identical settings so concat is clean
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], check=True)
    lst.append("file '" + os.path.abspath(out).replace("\\", "/") + "'")
open("seg_tmp/list_s22_24.txt", "w").write("\n".join(lst))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg_tmp/list_s22_24.txt", "-c", "copy",
                "-movflags", "+faststart", "Saraighat_v2_S22-S24_720p.mp4"], check=True)
print("joined -> renders/Saraighat_v2_S22-S24_720p.mp4")
