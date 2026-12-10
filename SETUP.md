# Single-node training environment on Zaros

The lab project lives under `~/rsi-asi-library` on Zaros. Its container sees the same directory at `/lab`. The adapter experiment can use an offline BF16 checkpoint and a project-owned Python environment.

| Component | Pinned location or version |
| --- | --- |
| Public model | `Qwen/Qwen2.5-Coder-1.5B-Instruct`, revision `2e1fd397ee46e1388853d2af2c993145b0f1098a` |
| Container checkpoint directory | `/lab/models/Qwen2.5-Coder-1.5B-Instruct/2e1fd397ee46e1388853d2af2c993145b0f1098a` |
| Per-file checkpoint hashes | `/lab/runtime/model-files.json` |
| Cached Linux ARM64 image | `neuralese-pytorch-hf:tf4576-v2`, image ID `sha256:eb0748278f3f1e98581b53a5bd6760ba1ae42d84a007babc40ad8e116e4fb80b` |
| GPU and runtime | GB10, compute capability 12.1, driver 580.196.07, CUDA 13.3, PyTorch `2.13.0a0+8145d630e8.nv26.06` |
| Python in container | `/lab/runtime/venv/bin/python`, Python 3.12.3 |
| Model and adapter libraries | Transformers 4.57.6, PEFT 0.18.1, Accelerate 1.14.0, TRL 0.25.1 |
| Dataset and weight libraries | Datasets 5.0.0, Hugging Face Hub 0.36.2, safetensors 0.8.0 |

The pinned image contains NVIDIA’s PyTorch build. The virtual environment inherits its binary packages and adds only TRL. The checkpoint comes from the publisher’s pinned revision. [Qwen checkpoint](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct/tree/2e1fd397ee46e1388853d2af2c993145b0f1098a) · [TRL release](https://pypi.org/project/trl/0.25.1/)

## Verified on 9 December 2026

Zaros was idle at the initial check, with 118 GiB of unified memory available and 1.8 TiB of local disk free. No service needed stopping. Nine upstream files passed integrity verification. The BF16 file `model.safetensors` has 3,087,467,144 bytes and SHA-256 `c1b9b30e907950516ba3c646bdf570d8084c25a6410a0cdca80cf04b11bc13a8`.

The offline check passed. `Qwen2TokenizerFast` round-tripped a code snippet, rendered a chat template, and reported EOS ID 151645. PyTorch loaded all 1,543,714,304 base parameters on the GPU in BF16. Attaching rank-16 query/value adapters made 2,179,072 parameters trainable. Peak PyTorch allocation for this check was 2,985 MiB. A training run will also need memory for activations, gradients and optimizer state.

The five files in `lab/attention_patch/` were staged and compared with controller-side checksums. They are available inside the container at `/lab/lab/attention_patch/`. Experiment scores, training throughput and training memory remain unmeasured on this node.

## Reproduce the setup

From a controller with the repository and the Zaros SSH alias, copy the setup scripts. The commands below keep all persistent files in the lab directory on that node.

```bash
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes Zaros 'mkdir -p ~/rsi-asi-library/{environment,runtime,models,lab}'
rsync -a environment/ Zaros:rsi-asi-library/environment/
rsync -a --exclude __pycache__/ lab/ Zaros:rsi-asi-library/lab/
rsync -acni --exclude __pycache__/ lab/ Zaros:rsi-asi-library/lab/
ssh Zaros
```

In a Bash shell **on Zaros**, define the image and project mount for the session. The image ID requires the image to be cached on the node. An identically named tag can point at a different image.

```bash
lab_dir="$HOME/rsi-asi-library"
lab_image=sha256:eb0748278f3f1e98581b53a5bd6760ba1ae42d84a007babc40ad8e116e4fb80b
docker image inspect --format '{{.Id}} {{.Architecture}}' "$lab_image"
lab_args=(--rm --user "$(id -u):$(id -g)" -e HOME=/tmp)
lab_rw=(--mount "type=bind,src=$lab_dir,dst=/lab")
lab_ro=(--mount "type=bind,src=$lab_dir,dst=/lab,readonly")
```

To recreate the virtual environment in a fresh project directory and fetch the checkpoint, run the following commands on Zaros. Initialization requires internet access to the package index and the public Hub. The download checks the revision, file sizes, LFS SHA-256 hashes and Git blob identities. It writes a SHA-256 manifest for offline verification.

```bash
docker run "${lab_args[@]}" "${lab_rw[@]}" --entrypoint bash "$lab_image" -ec '
  python -m venv --system-site-packages /lab/runtime/venv
  /lab/runtime/venv/bin/python -m pip install --disable-pip-version-check trl==0.25.1
'
docker run "${lab_args[@]}" "${lab_rw[@]}" \
  -e HF_HUB_DISABLE_TELEMETRY=1 -e HF_HUB_DISABLE_XET=1 \
  --entrypoint /lab/runtime/venv/bin/python "$lab_image" /lab/environment/stage_model.py
```

## Offline readiness check

The following command reads the staged files, exercises BF16 CUDA matrix multiplication on the GB10, loads all weights onto the GPU and attaches rank-16 adapters to the query and value projections. It prints the package versions and counts the trainable parameters. It opens no service and produces no model generations, weight updates or checkpoint files. The read-only mount protects the staged inputs during the check. [Verification script](environment/verify_setup.py)

```bash
docker run "${lab_args[@]}" "${lab_ro[@]}" --network none --gpus all \
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e PYTHONDONTWRITEBYTECODE=1 \
  --entrypoint /lab/runtime/venv/bin/python "$lab_image" /lab/environment/verify_setup.py
```
