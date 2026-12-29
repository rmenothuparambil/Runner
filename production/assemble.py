#!/usr/bin/env python3
"""Assemble actual rendered shots; never substitute generated placeholders."""
import argparse,json,pathlib,subprocess
def run(cmd):
    print("+"," ".join(map(str,cmd)),flush=True); subprocess.run(cmd,check=True)
def main():
    p=argparse.ArgumentParser(); p.add_argument("--manifest",default="production/manifest.example.json"); p.add_argument("--shots-dir",default="outputs/shots"); p.add_argument("--output",default="outputs/final-film.mp4"); p.add_argument("--music",default=None); a=p.parse_args()
    manifest=json.loads(pathlib.Path(a.manifest).read_text(encoding="utf-8")); folder=pathlib.Path(a.shots_dir); clips=[]
    for shot in manifest["shots"]:
        matches=[x for x in folder.glob(shot["id"]+".*") if x.suffix.lower() in (".mp4",".mov",".webm")]
        if not matches: raise SystemExit(f"Missing real rendered clip for {shot['id']}; refusing to fabricate footage.")
        clips.append(matches[0])
    folder.mkdir(parents=True,exist_ok=True); pathlib.Path(a.output).parent.mkdir(parents=True,exist_ok=True); normalized=[]
    for i,clip in enumerate(clips):
        dest=folder/f"_normalized_{i:03d}.mp4"
        run(["ffmpeg","-y","-i",str(clip),"-vf","scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=24,format=yuv420p","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-ar","48000","-ac","2",str(dest)]); normalized.append(dest)
    listing=folder/"_concat.txt"; listing.write_text("".join("file '"+x.resolve().as_posix().replace("'","'\\\\''")+"'\n" for x in normalized),encoding="utf-8")
    joined=pathlib.Path(a.output).with_name(pathlib.Path(a.output).stem+"_joined.mp4")
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(joined)])
    if a.music: run(["ffmpeg","-y","-i",str(joined),"-stream_loop","-1","-i",a.music,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",a.output]); joined.unlink(missing_ok=True)
    else: joined.replace(a.output)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","json",a.output],capture_output=True,text=True,check=True)
    info=json.loads(probe.stdout)["format"]; duration=float(info["duration"]); size=int(info["size"])
    if duration<5 or size<100000: raise SystemExit(f"Final MP4 validation failed: {duration}s, {size} bytes")
    report={"file":a.output,"duration_seconds":round(duration,2),"size_bytes":size,"shot_count":len(clips),"validation":"passed"}
    pathlib.Path(a.output+".json").write_text(json.dumps(report,indent=2),encoding="utf-8"); print(json.dumps(report,indent=2))
if __name__=="__main__": main()
