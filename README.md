# VideoBesalt

Turn a single shaded image into an untextured GLB on Windows using native [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and [TRELLIS.2](https://github.com/microsoft/TRELLIS.2). VideoBesalt is a launcher and queue client, not a new model. It keeps the workspace separate, uses disk-backed low-VRAM loading, checks memory before submitting, and flags nearly flat geometry.

## Quick start (Windows CMD)

Use a working NVIDIA CUDA installation of ComfyUI with native TRELLIS.2 nodes and `--fast-disk` support. The native pipeline was exercised on an RTX 5070 with ComfyUI 0.46.0, Python 3.12 and PyTorch 2.10 CUDA 13.0. The client needs Python 3.11+, curl.exe and nvidia-smi. Use a fast local disk with room for over 8 GB of weights plus cache and output. No custom node pack required.

```bat
git clone https://github.com/akodoreign/VideoBesalt.git
cd VideoBesalt
python -m pip install -r requirements.txt
python test_gate.py
python install.py
set "COMFY_ROOT=C:\path\to\ComfyUI"
set "COMFY_PYTHON=C:\path\to\venv\Scripts\python.exe"
launch.cmd
```

Replace both example paths. `COMFY_ROOT` contains `main.py`; `COMFY_PYTHON` runs that installation. Leave the launcher open. It binds to 127.0.0.1:8190 and disables custom and API nodes. `install.py` downloads and SHA-256 checks the pinned [Comfy-Org weights](https://huggingface.co/Comfy-Org/TRELLIS.2), including the optional texture VAE. Review upstream model terms first. No weights, artwork or third-party runtime are included.

## Run one job

Place an image you can use in `input/subject.png`. Try a square RGB image with one centered, well-lit object against black. Composite transparency yourself: this graph reads RGB. In another terminal in the same directory:

```bat
python run.py subject.png
python run.py subject.png --submit
```

The first command checks nodes and model names without inference. The second runs 12 structure and 20 shape steps. `--smoke` cuts both to four for diagnostics only. `shape-api.json` is an API graph, not an editor layout. Outputs go to `output/VideoBesalt/`; look under `receipts/` for the graph, prompt ID and completed history.

**One model workflow at a time.** Unload other models before starting. The client checks queues on ports 8188–8190, some competing Windows processes, 16 GiB available RAM and 9600 MiB free VRAM on a single GPU. These checks do not reserve hardware. It requests interruption below 9.5 GiB available RAM or after 360 seconds. Check the queue before retrying. After saving output and verifying `curl.exe http://127.0.0.1:8190/queue` shows no active or pending jobs, stop your own idle launcher with Ctrl+C and confirm memory recovery with `nvidia-smi` before switching models.

## What to check

A pixel-art crab produced a sheet only 0.00022 units deep at unit width. A shaded three-quarter view of a crab produced depth 0.884 with the same seeds and settings. Some limbs still needed repair. Try changing the source before increasing sampling steps.

`python mesh_gate.py path\to\mesh.glb` checks the reported bounding dimensions of a single-mesh GLB. It flags an axis at or below 1% of the longest side. This heuristic is for volumetric subjects, not thin sheets. Inspect side and rear views, contacts and disconnected parts in a 3D editor. No automatic retopology, rigging or texture generation.

Workflow adapted from the [ComfyUI TRELLIS.2 template](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/3d_pixal3d_trellis2_image_to_model.json). Upstream software and models retain their own terms.

[☕ Buy me a coffee](https://buymeacoffee.com/akodoreign)
