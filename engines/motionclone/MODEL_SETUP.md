# MotionClone — Isolated GPU Setup & Model Download Instructions

> **Status in current environment:** `INTEGRATION PREPARED — GPU EXECUTION BLOCKED`  
> Do **not** install these dependencies or download model weights on CPU-only VMs.  
> **License notice:** `LPengYang/MotionClone` (`8b3d937f005a90c2950c2ec96332fa5c34190c70`) has **no `LICENSE` file** in the upstream repository. This workspace stores only this reference manifest and compatibility checker; no upstream Python source files are vendored.

## 1. Clone & Create Isolated Conda Environment (On an NVIDIA CUDA Host)

```bash
git clone https://github.com/LPengYang/MotionClone.git /opt/motionclone
git -C /opt/motionclone checkout 8b3d937f005a90c2950c2ec96332fa5c34190c70
conda env create -f engines/motionclone/environment-gpu.yaml
conda activate motionclone-gpu
```

## 2. Download Required Pretrained Weights (~10–12 GB+ weights, ~25 GB+ total with env)

1. **Stable Diffusion v1.5** → `models/StableDiffusion/`  
   `git lfs install && git clone https://huggingface.co/runwayml/stable-diffusion-v1-5 models/StableDiffusion/`
2. **RealisticVision V5.1** (`.safetensors`, review Civitai model license) → `models/DreamBooth_LoRA/`  
   Source: https://civitai.com/models/4201?modelVersionId=130072
3. **AnimateDiff v3 Motion Modules** → `models/Motion_Module/`  
   Files: `v3_sd15_adapter.ckpt`, `v3_sd15_mm.ckpt` from https://huggingface.co/guoyww/animatediff
4. **SparseCtrl Checkpoints** (I2V & sketch guidance) → `models/SparseCtrl/`  
   Files: `v3_sd15_sparsectrl_rgb.ckpt`, `v3_sd15_sparsectrl_scribble.ckpt` from https://huggingface.co/guoyww/animatediff

Never commit model weights (`*.ckpt`, `*.safetensors`, `*.pt`, `*.bin`) to Git.

## 3. Run GPU-Ready Commands (After `check_compatibility.py` Reports Ready)

```bash
python t2v_video_sample.py --inference_config "configs/t2v_camera.yaml" --examples "configs/t2v_camera.jsonl"
python t2v_video_sample.py --inference_config "configs/t2v_object.yaml" --examples "configs/t2v_object.jsonl"
python i2v_video_sample.py --inference_config "configs/i2v_rgb.yaml" --examples "configs/i2v_rgb.jsonl"
python i2v_video_sample.py --inference_config "configs/i2v_sketch.yaml" --examples "configs/i2v_sketch.jsonl"
```
