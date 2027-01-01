import os, zipfile, requests, glob, json, time
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("work")
ROOT.mkdir(exist_ok=True)
ARTIFACT_ZIP = ROOT / "reference50.zip"
headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}
api = "https://api.github.com/repos/rmenothuparambil/Runner/actions/runs/53163135470/artifacts"
r = requests.get(api, headers=headers, timeout=60)
r.raise_for_status()
arts = r.json().get("artifacts", [])
matches = [a for a in arts if a.get("name") == "first-drug-50-original-16x9-frames"]
if not matches:
    raise RuntimeError("Could not find original 50-frame reference artifact in run 53163135470")
z = requests.get(matches[0]["archive_download_url"], headers=headers, timeout=180)
z.raise_for_status()
ARTIFACT_ZIP.write_bytes(z.content)
with zipfile.ZipFile(ARTIFACT_ZIP) as archive:
    archive.extractall(ROOT / "reference")
frames = sorted(glob.glob(str(ROOT / "reference" / "**" / "*.png"), recursive=True))
if not frames:
    raise RuntimeError("No PNG reference frames found in original artifact")
reference_full = Image.open(frames[0]).convert("RGB")
# Extract the protagonist from the left third of the original 16:9 frame.
w, h = reference_full.size
character = reference_full.crop((int(w*0.00), int(h*0.08), int(w*0.38), int(h*0.98)))
# Keep a square character/style reference without distorting proportions.
side = max(character.size)
canvas = Image.new("RGB", (side, side), (12, 18, 31))
canvas.paste(character, ((side-character.width)//2, (side-character.height)//2))
character = canvas.resize((512, 512), Image.Resampling.LANCZOS)
character.save(ROOT / "character-reference.png")
# Also save the full original frame to prove which supplied art was used.
reference_full.thumbnail((1280, 720), Image.Resampling.LANCZOS)
reference_full.save(ROOT / "original-reference-frame.jpg", quality=92)

import torch
from diffusers import StableDiffusionImg2ImgPipeline, DPMSolverMultistepScheduler
torch.set_num_threads(2)
model_id = "stable-diffusion-v1-5/stable-diffusion-v1-5"
print("Using stable Diffusers img2img baseline; IP-Adapter compatibility remains unresolved.")
pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
    model_id, torch_dtype=torch.float32, safety_checker=None
)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe = pipe.to("cpu")
pipe.enable_attention_slicing()
pipe.set_progress_bar_config(disable=True)

# Use the actual supplied 16:9 reference frame as img2img conditioning.
# This is an honest baseline, not IP-Adapter identity conditioning.
source_image = reference_full.resize((512, 288), Image.Resampling.LANCZOS)
scenes = [
    ("01_first_exposure", "Wide 16:9 hand-drawn documentary scene. Cream round-headed stickman in dark charcoal hoodie hesitating in an apartment party doorway. Distant friend silhouettes, warm amber lights, deep navy shadows, restrained red accents, clean expressive linework."),
    ("02_reward_learning", "Wide 16:9 neuroscience illustration. Small cream round-headed stickman in dark hoodie seen from behind below a huge translucent brain. Amber reward pathway and neural nodes glow in dark navy space, subtle red accents, editorial hand-drawn linework."),
    ("03_memory_association", "Wide 16:9 symbolic illustration. Cream round-headed stickman in dark hoodie stands in a long corridor facing floating memory panels: party lights, phone alert, familiar street. Strong vanishing point, navy charcoal palette, amber rim light, muted red."),
    ("04_tolerance", "Wide 16:9 hand-drawn scene. Cream round-headed stickman in dark hoodie sits alone on a bed; oversized clock shadow crosses the wall and faint repeated silhouettes suggest tolerance. Side view, sparse room, navy charcoal, muted amber lamp."),
    ("05_recovery", "Wide 16:9 hopeful hand-drawn scene. Cream round-headed stickman in dark hoodie walks up broad outdoor steps toward pale dawn; distant city skyline, soft clouds, long shadows, warm amber sunrise against navy foreground.")
]
outdir = ROOT / "generated"
outdir.mkdir(exist_ok=True)
for name, prompt in scenes:
    start_time = time.time()
    result = pipe(
        prompt=prompt,
        negative_prompt="photorealistic, realistic human face, extra limbs, text, watermark, blurry, low quality",
        image=source_image,
        strength=0.82,
        num_inference_steps=12,
        guidance_scale=7.0
    )
    image = result.images[0].convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    image.save(outdir / f"{name}.jpg", quality=94)
    print(f"GENERATED {name} in {time.time()-start_time:.1f}s")

files = sorted(outdir.glob("*.jpg"))
thumbs = []
for f in files:
    im = Image.open(f).convert("RGB")
    im.thumbnail((640, 360))
    tile = Image.new("RGB", (660, 400), "white")
    tile.paste(im, ((660-im.width)//2, 8))
    ImageDraw.Draw(tile).text((12, 374), f.stem, fill="black")
    thumbs.append(tile)
sheet = Image.new("RGB", (660, 400*len(thumbs)), "#20242b")
for i, im in enumerate(thumbs):
    sheet.paste(im, (0, i*400))
sheet.save(ROOT / "imagegen-contact-sheet.jpg", quality=92)
(ROOT / "diagnostics.json").write_text(json.dumps({
    "method": "Stable Diffusion 1.5 img2img baseline; IP-Adapter integration unresolved",
    "reference_pack_frames_found": len(frames),
    "reference_frame_used": Path(frames[0]).name,
    "conditioning": "Original supplied 16:9 reference frame used as img2img init image; not identity-locked",
    "output_count": len(files),
    "resolution": "1280x720",
    "images": [str(x) for x in files]
}, indent=2))
print("DONE", json.dumps({"images": [str(x) for x in files], "contact_sheet": str(ROOT/"imagegen-contact-sheet.jpg")}))
