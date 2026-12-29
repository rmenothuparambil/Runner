# ComfyUI workflow required for production rendering
The renderer needs a ComfyUI API-format JSON export, not the normal canvas workflow JSON.

1. Install current ComfyUI and its official LTX-2.5 nodes/templates.
2. Load the official LTX-2.5 Image-to-Video workflow and verify it queues successfully.
3. Export/download it in API format (node-ID keyed JSON accepted by POST /prompt).
4. Commit it here as ltx25_i2v_api.json.
5. Edit production/node_mapping.json with exact node IDs and input names from that export.
6. Commit original reference images for every shot in the manifest.

Official guides:
- https://docs.ltx.io/open-source-model/integration-tools/comfy-ui
- https://docs.ltx.io/open-source-model/usage-guides/image-to-video/
- https://github.com/Lightricks/ComfyUI-LTXVideo/tree/master/example_workflows/2.5

GitHub Actions secrets:
- COMFYUI_BASE_URL: reachable HTTPS ComfyUI API endpoint.
- COMFYUI_API_TOKEN: optional bearer token for the endpoint.

The GitHub runner orchestrates a remote GPU; it does not provide an LTX-2.5 inference GPU. The ComfyUI server must have compatible models and custom nodes installed. Never commit endpoint credentials.
