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
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
torch.set_num_threads(2)
model_id = "stable-diffusion-v1-5/stable-diffusion-v1-5"
print("Loading SD 1.5 base model and real IP-Adapter reference conditioning...")
pipe = StableDiffusionPipeline.from_pretrained(
    model_id, torch_dtype=torch.float32, safety_checker=None
)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="models", weight_name="ip-adapter_sd15.safetensors")
pipe.set_ip_adapter_scale(0.70)
pipe = pipe.to("cpu")
pipe.enable_attention_slicing()
pipe.set_progress_bar_config(disable=True)

scenes = [
    ("01_first_exposure", "Wide cinematic 16:9 editorial illustration, a small cream round-headed stickman protagonist wearing the exact dark charcoal hoodie and trousers from the reference, standing at the entrance of a crowded apartment party, unsure and hesitant, foreground doorway framing, silhouettes of friends and warm practical lights in the distance, no table, no window, deep navy shadows, restrained amber and muted red accents, premium hand-drawn 2D documentary art, crisp expressive linework, textured painted background."),
    ("02_reward_learning", "Wide cinematic 16:9 neuroscience documentary illustration, the same cream round-headed stickman protagonist in the same dark charcoal hoodie and trousers from the reference, small figure seen from behind at the bottom of frame, enormous translucent human brain floating in a dark scientific space above, glowing amber reward pathway connecting several neural nodes, subtle muted red highlights, deep navy background, premium hand-drawn 2D editorial illustration, clean linework, no room, no furniture."),
    ("03_memory_association", "Wide cinematic 16:9 symbolic documentary illustration, the same cream round-headed stickman protagonist in the same dark charcoal hoodie and trousers from the reference, standing in a long dark corridor facing several floating memory panels showing blurred party lights, a phone notification and familiar places, visual metaphor for learned cues and memory, dramatic perspective vanishing point, navy and charcoal palette with amber rim light and restrained muted red, premium hand-drawn 2D illustration, no table, no window."),
    ("04_tolerance", "Wide cinematic 16:9 hand-drawn documentary illustration, the same cream round-headed stickman protagonist in the same dark charcoal hoodie and trousers from the reference, seated alone on the edge of a bed in a sparse apartment, a large clock shadow stretches across the wall and repeated faint echo silhouettes suggest escalating tolerance, emotionally restrained, side view composition, deep navy and charcoal palette, muted amber lamp, premium 2D editorial art, no party, no table."),
    ("05_recovery", "Wide cinematic 16:9 hopeful hand-drawn documentary illustration, the same cream round-headed stickman protagonist in the same dark charcoal hoodie and trousers from the reference, walking up a broad outdoor stairway toward a pale dawn horizon, city skyline and soft clouds in distance, long cinematic shadows, subtle warm amber sunrise against deep navy foreground, calm determined posture, premium minimalist 2D editorial illustration, clean expressive linework.")
]
outdir = ROOT / "generated"
outdir.mkdir(exist_ok=True)
for name, prompt in scenes:
    start = time.time()
    result = pipe(
        prompt=prompt,
        negative_prompt="photorealistic, different character, different clothes, realistic human face, extra limbs, text, watermark, blurry, low quality, table, window",
        ip_adapter_image=character,
        width=512, height=288,
        num_inference_steps=8, guidance_scale=6.0
    )
    image = result.images[0].convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    image.save(outdir / f"{name}.jpg", quality=94)
    print(f"GENERATED {name} in {time.time()-start:.1f}s")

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
    "method": "Stable Diffusion 1.5 + actual h94/IP-Adapter SD15 weights",
    "reference_pack_frames_found": len(frames),
    "reference_frame_used": Path(frames[0]).name,
    "conditioning": "IP-Adapter image conditioning; character crop extracted from supplied 16:9 frame",
    "output_count": len(files),
    "resolution": "1280x720",
    "images": [str(x) for x in files]
}, indent=2))
print("DONE", json.dumps({"images": [str(x) for x in files], "contact_sheet": str(ROOT/"imagegen-contact-sheet.jpg")}))
