import os, zipfile, requests, glob, json, time
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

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
artifact = matches[0]
z = requests.get(artifact["archive_download_url"], headers=headers, timeout=180)
z.raise_for_status()
ARTIFACT_ZIP.write_bytes(z.content)
with zipfile.ZipFile(ARTIFACT_ZIP) as archive:
    archive.extractall(ROOT / "reference")
candidates = glob.glob(str(ROOT / "reference" / "**" / "frame_01.png"), recursive=True)
if not candidates:
    candidates = glob.glob(str(ROOT / "reference" / "**" / "*.png"), recursive=True)
if not candidates:
    raise RuntimeError("No PNG reference frames found in original artifact")
reference = Image.open(candidates[0]).convert("RGB")
# Use the original frame as the image-to-image visual anchor, center-cropped to 512 square.
reference = ImageOps.fit(reference, (512, 512), method=Image.Resampling.LANCZOS)
reference.save(ROOT / "reference-anchor.png")

import torch
from diffusers import AutoPipelineForImage2Image
torch.set_num_threads(2)
model_id = "stabilityai/sd-turbo"
pipe = AutoPipelineForImage2Image.from_pretrained(model_id, torch_dtype=torch.float32, use_safetensors=True)
pipe = pipe.to("cpu")
pipe.set_progress_bar_config(disable=True)

scenes = [
    ("01_first_exposure", "A premium minimalist hand-drawn 2D documentary illustration, same recurring protagonist as the reference: small cream-white round head, tiny dark eyes, dark charcoal hoodie and trousers, thin dark limbs. The young adult stands alone at the edge of a dim apartment gathering, uncertain expression, other people softly blurred in the background, cinematic navy shadows and restrained amber practical light, editorial composition, clean expressive linework, textured painted background, 16:9 film still."),
    ("02_reward_learning", "A premium minimalist hand-drawn 2D neuroscience documentary illustration, same recurring cream-headed protagonist in a dark charcoal hoodie, shown in profile while a large elegant translucent brain silhouette glows behind him, subtle amber neural pathways and small synaptic sparks, deep navy and charcoal palette, restrained muted red accents, cinematic lighting, sophisticated editorial illustration, clean consistent character design, 16:9 film still."),
    ("03_memory_association", "A premium minimalist hand-drawn 2D documentary illustration, same recurring cream-headed protagonist wearing a dark charcoal hoodie and trousers, looking at a glowing memory-like doorway with faint symbolic fragments of a party and a phone reflected in it, visual metaphor for learned associations, deep navy background, amber rim light, muted red details, cinematic composition, elegant hand-drawn linework, 16:9 film still.")
]
outdir = ROOT / "generated"
outdir.mkdir(exist_ok=True)
for name, prompt in scenes:
    start = time.time()
    result = pipe(prompt=prompt, image=reference, strength=0.72, num_inference_steps=2, guidance_scale=0.0)
    image = result.images[0].convert("RGB")
    image = ImageOps.fit(image, (1280, 720), method=Image.Resampling.LANCZOS)
    image.save(outdir / f"{name}.jpg", quality=92)
    print(f"GENERATED {name} in {time.time()-start:.1f}s")

files = sorted(outdir.glob("*.jpg"))
thumbs = []
for f in files:
    im = Image.open(f).convert("RGB")
    im.thumbnail((640, 360))
    tile = Image.new("RGB", (660, 400), "white")
    tile.paste(im, ((660-im.width)//2, 8))
    d = ImageDraw.Draw(tile)
    d.text((12, 374), f.stem, fill="black")
    thumbs.append(tile)
sheet = Image.new("RGB", (660, 400*len(thumbs)), "#20242b")
for i, im in enumerate(thumbs):
    sheet.paste(im, (0, i*400))
sheet.save(ROOT / "imagegen-contact-sheet.jpg", quality=90)
print("DONE", json.dumps({"images": [str(x) for x in files], "contact_sheet": str(ROOT/"imagegen-contact-sheet.jpg")}))
