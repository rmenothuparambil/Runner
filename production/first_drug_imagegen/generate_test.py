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
from diffusers import StableDiffusionPipeline, EulerAncestralDiscreteScheduler
torch.set_num_threads(2)
model_id = "stable-diffusion-v1-5/stable-diffusion-v1-5"
print("Using detailed text-to-image baseline with a consistent written character bible.")
pipe = StableDiffusionPipeline.from_pretrained(
    model_id, torch_dtype=torch.float32, safety_checker=None
)
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
pipe = pipe.to("cpu")
pipe.enable_attention_slicing()
pipe.set_progress_bar_config(disable=True)

# A text-to-image pass avoids forcing every scene into the composition of the
# first reference frame. Character continuity is specified consistently in
# every prompt; this is not an identity-locked IP-Adapter workflow.
character_bible = (
    "same recurring simple stylized stickman protagonist, perfectly round warm ivory head, "
    "two tiny black dot eyes, no nose, small expressive mouth, dark charcoal hoodie, "
    "black slim trousers, thin charcoal arms and legs, simple clean silhouette"
)
style_bible = (
    "premium hand-drawn 2D editorial documentary illustration, cinematic composition, "
    "crisp ink outlines, subtle paper grain, layered atmospheric background, "
    "deep midnight navy and charcoal palette, restrained amber practical lights, "
    "small muted crimson accents, strong readable silhouettes, sophisticated visual storytelling"
)
scenes = [
    ("01_first_exposure",
     "Wide establishing shot inside a crowded apartment party at night. The protagonist stands alone in the foreground near an open doorway, hesitant and curious. In the middle distance, three softly blurred friends talk beside a table with cups; warm string lights, window reflections, coat rack and sofa establish a believable room. Leave clear negative space around the protagonist. " + character_bible + ". " + style_bible),
    ("02_reward_learning",
     "Wide cinematic neuroscience explainer scene. The protagonist stands small at lower left looking up at a large translucent illustrated human brain floating across the right two thirds. A single amber reward pathway lights up from the midbrain toward the front of the brain, with delicate connected neural nodes and subtle glowing synapses. Scientific editorial diagram integrated into a dark navy studio space, no labels or text. " + character_bible + ". " + style_bible),
    ("03_memory_association",
     "Deep perspective corridor, wide 16:9 frame. The protagonist stands in the foreground facing away, slightly turned toward three floating memory windows receding into the distance: amber party lights, a glowing phone notification, and a familiar street corner after rain. Thin luminous threads connect the windows to a small glowing point near the head, suggesting learned associations. Layered depth, reflections on floor, clear focal hierarchy. " + character_bible + ". " + style_bible),
    ("04_tolerance",
     "Intimate wide side view of a modest bedroom late at night. The protagonist sits on the edge of an unmade bed, shoulders slumped, looking toward a small bedside clock. A large clock-shaped shadow stretches across the wall; repeated faint ghosted outlines of the same figure subtly suggest repetition and tolerance. Add window blinds, bedside lamp, folded clothes and quiet environmental detail without clutter. " + character_bible + ". " + style_bible),
    ("05_recovery",
     "Hopeful wide cinematic dawn scene. The protagonist walks up broad concrete steps from a dark foreground toward a quiet city park and distant skyline. A pale amber sunrise breaks through layered clouds; small plants grow between step edges, a few birds cross the sky, and long soft shadows lead the eye forward. The figure remains the clear focal point, with an open bright horizon and calm atmosphere. " + character_bible + ". " + style_bible)
]
outdir = ROOT / "generated"
outdir.mkdir(exist_ok=True)
negative_prompt = (
    "photorealistic, realistic human, detailed human face, extra arms, extra legs, "
    "deformed hands, duplicate protagonist, inconsistent clothing, text, letters, watermark, "
    "logo, blurry, muddy details, oversaturated, low quality, cropped head, cropped feet"
)
for index, (name, prompt) in enumerate(scenes):
    start_time = time.time()
    generator = torch.Generator(device="cpu").manual_seed(2401 + index)
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        width=512,
        height=288,
        num_inference_steps=18,
        guidance_scale=7.5,
        generator=generator
    )
    image = result.images[0].convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    image.save(outdir / f"{name}.jpg", quality=95)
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
sheet.save(ROOT / "imagegen-contact-sheet.jpg", quality=94)
(ROOT / "diagnostics.json").write_text(json.dumps({
    "method": "Stable Diffusion 1.5 text-to-image baseline with repeated character/style prompt",
    "reference_pack_frames_found": len(frames),
    "reference_frame_used_for_visual_review": Path(frames[0]).name,
    "conditioning": "Textual character bible and style bible; no IP-Adapter identity lock",
    "output_count": len(files),
    "generation_resolution": "512x288",
    "preview_resolution": "1280x720",
    "steps": 18,
    "guidance_scale": 7.5,
    "images": [str(x) for x in files]
}, indent=2))
print("DONE", json.dumps({"images": [str(x) for x in files], "contact_sheet": str(ROOT/"imagegen-contact-sheet.jpg")}))