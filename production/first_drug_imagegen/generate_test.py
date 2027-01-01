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
from diffusers import ControlNetModel, StableDiffusionControlNetPipeline, EulerAncestralDiscreteScheduler
torch.set_num_threads(2)
model_id = "stable-diffusion-v1-5/stable-diffusion-v1-5"
controlnet_id = "lllyasviel/control_v11p_sd15_canny"
print("Loading SD1.5 with Canny ControlNet plus the official h94 IP-Adapter for character-reference conditioning.")
controlnet = ControlNetModel.from_pretrained(controlnet_id, torch_dtype=torch.float32)
pipe = StableDiffusionControlNetPipeline.from_pretrained(
    model_id, controlnet=controlnet, torch_dtype=torch.float32, safety_checker=None
)
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="models", weight_name="ip-adapter_sd15.bin")
pipe.set_ip_adapter_scale(0.70)
print("Loaded IP-Adapter reference weights; scale=0.70")
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
pipe = pipe.to("cpu")
pipe.enable_attention_slicing()
pipe.set_progress_bar_config(disable=True)

# Draw black-background/white-edge Canny-style guides. These are deliberately
# scene-specific: the protagonist's position and pose change with the story,
# while head/body proportions and clothing silhouette remain consistent.
guide_dir = ROOT / "composition-guides"
guide_dir.mkdir(exist_ok=True)
def line(draw, pts, width=3):
    draw.line(pts, fill=(245,245,245), width=width, joint="curve")
def ellipse(draw, box, width=3):
    draw.ellipse(box, outline=(245,245,245), width=width)
def stickman(draw, x, y, pose="stand", scale=1.0):
    # x,y is head centre; proportions kept identical across scenes.
    r=int(17*scale); torso=int(48*scale); leg=int(47*scale)
    ellipse(draw,(x-r,y-r,x+r,y+r),3)
    # hoodie shoulders and torso silhouette
    line(draw,[(x,y+r),(x,y+r+8*scale)],3)
    line(draw,[(x-19*scale,y+r+8*scale),(x+19*scale,y+r+8*scale),
               (x+16*scale,y+r+torso),(x-16*scale,y+r+torso),(x-19*scale,y+r+8*scale)],4)
    hip=y+r+torso
    if pose=="sit":
        line(draw,[(x-15*scale,hip),(x-34*scale,hip+17*scale),(x-34*scale,hip+40*scale)],4)
        line(draw,[(x+15*scale,hip),(x+37*scale,hip+16*scale),(x+52*scale,hip+16*scale)],4)
        line(draw,[(x-18*scale,y+r+16*scale),(x-37*scale,y+r+36*scale)],4)
        line(draw,[(x+18*scale,y+r+16*scale),(x+33*scale,y+r+40*scale)],4)
    elif pose=="walk":
        line(draw,[(x-13*scale,hip),(x-33*scale,hip+22*scale),(x-49*scale,hip+leg)],4)
        line(draw,[(x+13*scale,hip),(x+34*scale,hip+20*scale),(x+51*scale,hip+leg-8*scale)],4)
        line(draw,[(x-18*scale,y+r+15*scale),(x-33*scale,y+r+38*scale)],4)
        line(draw,[(x+18*scale,y+r+15*scale),(x+37*scale,y+r+31*scale)],4)
    else:
        line(draw,[(x-13*scale,hip),(x-20*scale,hip+leg),(x-25*scale,hip+leg+12*scale)],4)
        line(draw,[(x+13*scale,hip),(x+20*scale,hip+leg),(x+25*scale,hip+leg+12*scale)],4)
        if pose=="look":
            line(draw,[(x-18*scale,y+r+15*scale),(x-38*scale,y+r+2*scale)],4)
            line(draw,[(x+18*scale,y+r+15*scale),(x+39*scale,y+r+1*scale)],4)
        else:
            line(draw,[(x-18*scale,y+r+15*scale),(x-32*scale,y+r+43*scale)],4)
            line(draw,[(x+18*scale,y+r+15*scale),(x+32*scale,y+r+43*scale)],4)
def make_guide(kind):
    im=Image.new("RGB",(512,288),(0,0,0)); d=ImageDraw.Draw(im)
    if kind=="party":
        # room perspective, doorway, sofa, hanging lights, distant people
        line(d,[(12,30),(500,30),(500,270),(12,270),(12,30)],2)
        line(d,[(330,30),(330,235),(480,235),(480,30)],3)
        line(d,[(20,210),(65,190),(160,190),(185,210),(185,252),(20,252),(20,210)],3)
        for px in (240,285,360,420): ellipse(d,(px-4,105,px+4,113),2)
        stickman(d,118,105,"look",0.9)
        stickman(d,255,130,"stand",0.65); stickman(d,300,135,"stand",0.65)
        line(d,[(210,205),(295,205),(305,224),(200,224),(210,205)],3)
    elif kind=="brain":
        stickman(d,95,153,"look",0.85)
        # brain silhouette and lobes on right
        ellipse(d,(245,55,455,215),4)
        for box in [(270,75,350,145),(325,60,410,140),(350,125,435,190),(260,130,345,195)]:
            ellipse(d,box,2)
        line(d,[(305,170),(340,145),(370,125),(405,100)],4)
        for px,py in [(305,170),(340,145),(370,125),(405,100)]: ellipse(d,(px-5,py-5,px+5,py+5),2)
    elif kind=="memory":
        stickman(d,100,155,"look",0.9)
        for box in [(215,45,295,120),(315,80,395,155),(400,160,490,235)]:
            line(d,[(box[0],box[1]),(box[2],box[1]),(box[2],box[3]),(box[0],box[3]),(box[0],box[1])],3)
        line(d,[(125,170),(215,85),(315,120),(400,195)],2)
        line(d,[(20,20),(490,20),(490,265),(20,265)],1)
        for yy in (210,235,255): line(d,[(150,yy),(490,yy)],1)
    elif kind=="tolerance":
        # bedroom, bed, window, clock and seated protagonist
        line(d,[(12,25),(500,25),(500,270),(12,270),(12,25)],2)
        line(d,[(275,165),(480,165),(480,250),(275,250),(275,165)],4)
        line(d,[(275,165),(300,140),(455,140),(480,165)],3)
        stickman(d,145,120,"sit",0.9)
        ellipse(d,(390,45,450,105),3)
        line(d,[(420,75),(420,53)],3); line(d,[(420,75),(438,85)],3)
        line(d,[(25,70),(105,70),(105,120),(25,120),(25,70)],2)
        line(d,[(40,70),(40,120)],2); line(d,[(65,70),(65,120)],2); line(d,[(90,70),(90,120)],2)
    else:
        # ascending steps, horizon, park skyline and walking figure
        stickman(d,125,118,"walk",0.9)
        line(d,[(0,260),(512,260)],2)
        for i in range(5):
            yy=245-i*28; xx=160+i*48
            line(d,[(xx,yy),(512,yy)],3); line(d,[(xx,yy),(xx,yy-25)],2)
        line(d,[(260,100),(330,70),(390,92),(455,65),(512,90)],2)
        ellipse(d,(365,25,420,80),2)
        for xx,hh in [(30,65),(65,95),(470,80)]:
            line(d,[(xx,190-hh),(xx,190)],3)
            line(d,[(xx-18,190-hh+22),(xx+18,190-hh+22)],2)
    im.save(guide_dir/f"{kind}-canny-guide.png")
    return im

character_bible = (
    "one simple stylized stickman protagonist, perfectly round warm ivory cream head, "
    "two tiny black dot eyes, tiny subtle mouth, no nose, dark charcoal hoodie with clear hood, "
    "black slim trousers, thin charcoal arms and legs, same simple proportions, "
    "recognizable clean silhouette, single main character"
)
style_bible = (
    "premium hand-drawn 2D editorial documentary illustration, cinematic 16:9 composition, "
    "crisp confident ink outlines, subtle paper grain, rich layered environments, "
    "deep midnight navy and charcoal shadows, restrained warm amber lights, tiny muted crimson accents, "
    "beautifully art-directed animation concept art, detailed background but uncluttered focal subject"
)
scenes = [
    ("01_first_exposure","party",
     "A hesitant young stickman protagonist pauses in the foreground at the open doorway of a lively apartment party at night. Three secondary friends chat in soft focus beside a drinks table; string lights, sofa, coat rack, framed wall art, window reflections and warm practical lamps establish the room. The protagonist is clearly visible full body and is the focal point. "),
    ("02_reward_learning","brain",
     "A small stickman protagonist stands at lower left looking up at a huge translucent illustrated human brain filling the right half. Show a single glowing amber reward pathway with connected neural nodes and synapses inside the brain, like a premium science documentary graphic. No labels or writing. "),
    ("03_memory_association","memory",
     "A stickman protagonist stands in the foreground of a long atmospheric corridor, looking toward three floating memory panels receding in perspective: blurred amber party lights, a glowing phone notification, and a familiar rainy street corner. Fine glowing threads connect the panels toward the protagonist's head. "),
    ("04_tolerance","tolerance",
     "A tired stickman protagonist sits on the edge of an unmade bed in a modest bedroom late at night, shoulders slumped, looking toward a bedside clock. Add window blinds, bedside lamp, folded clothes, rumpled blanket and long clock-shaped shadow. The character is fully visible in a clear side view. "),
    ("05_recovery","recovery",
     "A hopeful stickman protagonist walks upward on broad concrete steps from a dark foreground toward a quiet city park and distant skyline at dawn. Add small plants between steps, a few birds, layered clouds and long amber sunrise shadows. Full-body character is clear and prominent. ")
]
outdir=ROOT/"generated"; outdir.mkdir(exist_ok=True)
negative_prompt=(
    "photorealistic human, realistic skin, detailed human face, multiple main characters, "
    "extra limbs, extra fingers, malformed anatomy, inconsistent clothing, text, letters, watermark, logo, "
    "blurry, muddy details, oversaturated, low quality, cropped head, cropped feet, empty scene"
)
for index,(name,kind,scene_text) in enumerate(scenes):
    guide=make_guide(kind)
    prompt=scene_text+character_bible+". "+style_bible
    generator=torch.Generator(device="cpu").manual_seed(3107+index)
    start=time.time()
    result=pipe(
        prompt=prompt, negative_prompt=negative_prompt, image=guide, ip_adapter_image=character,
        width=512,height=288,num_inference_steps=20,guidance_scale=8.0,
        controlnet_conditioning_scale=1.0, generator=generator
    )
    image=result.images[0].convert("RGB").resize((1280,720),Image.Resampling.LANCZOS)
    image.save(outdir/f"{name}.jpg",quality=95)
    print(f"GENERATED {name} in {time.time()-start:.1f}s")

files=sorted(outdir.glob("*.jpg"))
tiles=[]
for f in files:
    im=Image.open(f).convert("RGB"); im.thumbnail((640,360))
    tile=Image.new("RGB",(660,400),"white"); tile.paste(im,((660-im.width)//2,8))
    ImageDraw.Draw(tile).text((12,374),f.stem,fill="black"); tiles.append(tile)
sheet=Image.new("RGB",(660,400*len(tiles)),"#20242b")
for i,tile in enumerate(tiles): sheet.paste(tile,(0,i*400))
sheet.save(ROOT/"imagegen-contact-sheet.jpg",quality=94)
(ROOT/"diagnostics.json").write_text(json.dumps({
    "method":"Stable Diffusion 1.5 + Canny ControlNet + h94 IP-Adapter reference conditioning",
    "reference_pack_frames_found":len(frames),
    "character_reference_crop":"character-reference.png (from supplied 50-frame pack)",
    "conditioning":"Per-scene hand-drawn Canny-style composition/pose maps + supplied character crop through h94 IP-Adapter; identity consistency must be visually evaluated",
    "output_count":len(files),"generation_resolution":"512x288","preview_resolution":"1280x720",
    "steps":20,"guidance_scale":8.0,"ip_adapter":"h94/IP-Adapter/models/ip-adapter_sd15.bin","ip_adapter_scale":0.70,"controlnet":"lllyasviel/control_v11p_sd15_canny",
    "guides":[str(x) for x in sorted(guide_dir.glob("*.png"))],
    "images":[str(x) for x in files]
},indent=2))
print("DONE",json.dumps({"contact_sheet":str(ROOT/"imagegen-contact-sheet.jpg"),"count":len(files)}))
