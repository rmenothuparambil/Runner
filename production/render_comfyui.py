#!/usr/bin/env python3
"""Render image-anchored shots through a real remote ComfyUI API server."""
from __future__ import annotations
import argparse, json, os, pathlib, time
from urllib.parse import urljoin
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]

def load_json(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

def validate_manifest(data):
    shots = data.get("shots") if isinstance(data, dict) else None
    if not isinstance(shots, list) or not shots: raise ValueError("Manifest needs a non-empty shots array")
    for i, shot in enumerate(shots, 1):
        for key in ("id", "image", "prompt"):
            if not shot.get(key): raise ValueError(f"Shot {i} missing {key}")
        if float(shot.get("duration_seconds", 5)) <= 0: raise ValueError(f"Shot {i} duration must be positive")
    return shots

class ComfyClient:
    def __init__(self, base_url, token=None):
        self.base = base_url.rstrip("/") + "/"
        self.s = requests.Session()
        if token: self.s.headers["Authorization"] = "Bearer " + token
    def request(self, method, path, **kwargs):
        r = self.s.request(method, urljoin(self.base, path.lstrip("/")), timeout=90, **kwargs)
        r.raise_for_status()
        return r
    def upload(self, path):
        with open(path, "rb") as f:
            result = self.request("POST", "/upload/image", files={"image": (pathlib.Path(path).name, f)}, data={"type":"input","overwrite":"true"}).json()
        if not result.get("name"): raise RuntimeError("ComfyUI image upload did not return a name")
        return result["name"]
    def queue(self, graph):
        result = self.request("POST", "/prompt", json={"prompt":graph}).json()
        if not result.get("prompt_id"): raise RuntimeError("ComfyUI rejected the workflow: " + json.dumps(result)[:1000])
        return result["prompt_id"]
    def wait(self, pid, timeout=7200):
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            entry=self.request("GET",f"/history/{pid}").json().get(pid)
            if entry:
                status=entry.get("status",{})
                if status.get("status_str")=="error": raise RuntimeError("ComfyUI generation failed: "+str(status))
                found=[]
                def walk(x):
                    if isinstance(x,dict):
                        if x.get("filename") and x.get("type") in ("output","temp"): found.append(x)
                        for v in x.values(): walk(v)
                    elif isinstance(x,list):
                        for v in x: walk(v)
                walk(entry.get("outputs",{}))
                if found: return found
            time.sleep(5)
        raise TimeoutError(f"ComfyUI job {pid} timed out")
    def download(self,item,path):
        r=self.request("GET","/view",params={"filename":item["filename"],"subfolder":item.get("subfolder",""),"type":item.get("type","output")})
        pathlib.Path(path).write_bytes(r.content)

def set_input(graph,node_id,input_name,value,label):
    node=graph.get(str(node_id))
    if not isinstance(node,dict): raise ValueError(f"{label}: node {node_id} missing")
    if input_name not in node.get("inputs",{}): raise ValueError(f"{label}: input {input_name} missing on node {node_id}")
    node["inputs"][input_name]=value

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",default="production/manifest.example.json")
    p.add_argument("--workflow",default="workflows/ltx25_i2v_api.json")
    p.add_argument("--mapping",default="production/node_mapping.json")
    p.add_argument("--output",default="outputs/shots")
    p.add_argument("--base-url",default=os.getenv("COMFYUI_BASE_URL"))
    p.add_argument("--token",default=os.getenv("COMFYUI_API_TOKEN"))
    p.add_argument("--timeout",type=int,default=7200)
    a=p.parse_args()
    if not a.base_url: raise SystemExit("COMFYUI_BASE_URL missing; no video generated.")
    shots=validate_manifest(load_json(a.manifest)); template=load_json(a.workflow); m=load_json(a.mapping)
    if not template or not all(isinstance(v,dict) and "class_type" in v for v in template.values()):
        raise SystemExit("Workflow must be ComfyUI API-format JSON (node id -> class_type/inputs).")
    out=pathlib.Path(a.output); out.mkdir(parents=True,exist_ok=True)
    client=ComfyClient(a.base_url,a.token); report=[]
    for i,shot in enumerate(shots,1):
        print(f"[{i}/{len(shots)}] Rendering {shot['id']}",flush=True)
        graph=json.loads(json.dumps(template))
        image=(ROOT/shot["image"]).resolve()
        if not image.is_file(): raise FileNotFoundError(f"Reference image missing: {image}")
        uploaded=client.upload(image)
        set_input(graph,m["image_node_id"],m.get("image_input","image"),uploaded,"image")
        set_input(graph,m["prompt_node_id"],m.get("prompt_input","text"),shot["prompt"],"prompt")
        if m.get("negative_node_id") is not None and shot.get("negative_prompt"):
            set_input(graph,m["negative_node_id"],m.get("negative_input","text"),shot["negative_prompt"],"negative prompt")
        if m.get("save_node_id") is not None:
            set_input(graph,m["save_node_id"],m.get("save_prefix_input","filename_prefix"),"runner/"+shot["id"],"save prefix")
        pid=client.queue(graph); outputs=client.wait(pid,a.timeout)
        videos=[x for x in outputs if pathlib.Path(x["filename"]).suffix.lower() in (".mp4",".webm",".mov")]
        if not videos: raise RuntimeError(f"ComfyUI job {pid} returned no video; outputs={outputs}")
        item=videos[0]; dest=out/(shot["id"]+pathlib.Path(item["filename"]).suffix.lower())
        client.download(item,dest)
        if dest.stat().st_size<50000: raise RuntimeError(f"Suspiciously small output: {dest}")
        report.append({"shot":shot["id"],"prompt_id":pid,"file":str(dest),"bytes":dest.stat().st_size})
        print(f"Real generated clip saved: {dest} ({dest.stat().st_size:,} bytes)",flush=True)
    (out/"render_report.json").write_text(json.dumps({"engine":"ComfyUI LTX-2.5","shots":report},indent=2),encoding="utf-8")

if __name__=="__main__": main()
