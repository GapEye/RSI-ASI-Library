# Training environment on the four GB10 nodes

Each node has its own local `~/rsi-asi-library`. The container sees it at `/lab` on that node. Independent adapter runs can use the same BF16 checkpoint, parent image, Python environment and task files across workers.

| Component | Pinned location or version |
| --- | --- |
| Public model | `Qwen/Qwen2.5-Coder-1.5B-Instruct`, revision `2e1fd397ee46e1388853d2af2c993145b0f1098a` |
| Container checkpoint directory | `/lab/models/Qwen2.5-Coder-1.5B-Instruct/2e1fd397ee46e1388853d2af2c993145b0f1098a` |
| Per-file checkpoint hashes | `/lab/runtime/model-files.json` |
| Cached Linux ARM64 image | `neuralese-pytorch-hf:tf4576-v2`, OCI image index `sha256:eb0748278f3f1e98581b53a5bd6760ba1ae42d84a007babc40ad8e116e4fb80b` |
| ARM64 image configuration | `sha256:a9948c886c0067a4a9bd14d9820e4638c765ff776a09d72ad0425a02d0d2dfa9` |
| GPU and runtime | GB10, compute capability 12.1, driver 580.196.07, CUDA 13.3, PyTorch `2.13.0a0+8145d630e8.nv26.06` |
| Python in container | `/lab/runtime/venv/bin/python`, Python 3.12.3 |
| Model and adapter libraries | Transformers 4.57.6, PEFT 0.18.1, Accelerate 1.14.0, TRL 0.25.1 |
| Dataset and weight libraries | Datasets 5.0.0, Hugging Face Hub 0.36.2, safetensors 0.8.0 |

The first 66 of the lab image’s 67 filesystem layers exactly match the cached ARM64 `nvcr.io/nvidia/pytorch:26.06-py3` image at `nvcr.io/nvidia/pytorch@sha256:43c018d6a12963f1a1bad85ef8574b5c2a978eec2be0ebcacfb87f69e0d210e1`. The 67th layer is local. The exact environment is preserved as a lab image export. This repository has no build recipe for recreating that last layer byte for byte. Outside labs can start with the public base and NVIDIA’s Spark fine-tuning instructions. [NVIDIA PyTorch container](https://catalog.ngc.nvidia.com/orgs/nvidia/containers/pytorch) · [Public Spark fine-tuning playbook](https://build.nvidia.com/spark/llama-factory/instructions)

The virtual environment inherits the image’s packages and adds only TRL. The checkpoint comes from the publisher’s pinned revision. [Qwen checkpoint](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct/tree/2e1fd397ee46e1388853d2af2c993145b0f1098a) · [TRL release](https://pypi.org/project/trl/0.25.1/)

## Verified on 9 December 2026

All four GPUs were idle at the initial checks. The NVMe and unified-memory figures are snapshots taken before staging. Each worker received its own copy of the checkpoint, runtime and task files over the cluster fabric.

| Node | GB10 system | Available unified memory | Free local NVMe |
| --- | --- | ---: | ---: |
| Zaros | NVIDIA DGX Spark | 118 GiB | 1.8 TiB |
| Guthix | NVIDIA DGX Spark | 117 GiB | 3.4 TiB |
| Saradomin | Acer Veriton GN100 | 117 GiB | 1.7 TiB |
| Zamorak | Acer Veriton GN100 | 117 GiB | 1.7 TiB |

The model manifest covers nine upstream files. The BF16 file `model.safetensors` has 3,087,467,144 bytes and SHA-256 `c1b9b30e907950516ba3c646bdf570d8084c25a6410a0cdca80cf04b11bc13a8`.

The offline check passed independently on all four nodes. Each node rehashed the nine checkpoint files and imported `SFTTrainer`. On each, `Qwen2TokenizerFast` round-tripped a code snippet, rendered a chat template, and reported EOS ID 151645. PyTorch loaded all 1,543,714,304 base parameters on the local GPU in BF16. Attaching rank-16 query/value adapters made 2,179,072 parameters trainable. Each node reported 2,985 MiB of peak PyTorch allocation for this check. A training run will also need memory for activations, gradients and optimizer state.

The five files in `lab/attention_patch/` and both setup scripts passed the controller’s checksum comparison on all four nodes. The task files are available at `/lab/lab/attention_patch/`. Zaros keeps its readiness result at `~/rsi-asi-library/runtime/verification.json`. Each other node keeps its result at `~/rsi-asi-library/runtime/import/verification.json`, alongside the export checksum. These measurements cover environment readiness. E0 and E1 subsequently used 1.216 GB10 GPU-hours. Future stages have separate proposed budgets. [Run report](https://github.com/GapEye/rsi-architecture-experiments/blob/361865d852a5295aa06f57dd576ec19358f1b76e/results/E1-results.md) · [Follow-on plan](EXPERIMENTS.md)

## Reproduce the setup

From a controller with the repository and the Zaros SSH alias, copy the setup scripts. The commands below keep all persistent files in the lab directory on that node.

```bash
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes Zaros 'mkdir -p ~/rsi-asi-library/{environment,runtime,models,lab}'
rsync -a environment/ Zaros:rsi-asi-library/environment/
rsync -a --exclude __pycache__/ lab/ Zaros:rsi-asi-library/lab/
rsync -acni --exclude __pycache__/ lab/ Zaros:rsi-asi-library/lab/
ssh Zaros
```

In a Bash shell **on the selected node**, resolve the immutable ID from the local cache. Zaros and Guthix return the OCI index digest. Saradomin and Zamorak return the ARM64 configuration digest. The ordered layer list and runtime configuration have matching hashes on all four systems. The following checks the local image before use.

```bash
lab_dir="$HOME/rsi-asi-library"
lab_tag=neuralese-pytorch-hf:tf4576-v2
lab_image=$(docker image inspect --format '{{.Id}}' "$lab_tag")
lab_index=sha256:eb0748278f3f1e98581b53a5bd6760ba1ae42d84a007babc40ad8e116e4fb80b
lab_config=sha256:a9948c886c0067a4a9bd14d9820e4638c765ff776a09d72ad0425a02d0d2dfa9
[[ "$lab_image" == "$lab_index" || "$lab_image" == "$lab_config" ]] || exit 1
test "$(docker image inspect --format '{{.Architecture}}' "$lab_image")" = arm64 || exit 1
docker image inspect --format '{{json .RootFS.Layers}}' "$lab_image" |
  sha256sum -c <(echo '588fa3cc97366ca92746427b5fb378f6989f95e914b5b957700883d52fc9ff19  -') || exit 1
docker image inspect --format '{{json .Config}}' "$lab_image" |
  sha256sum -c <(echo 'e76328e5701525e71120ad81ecc45eb8f8a54975a3513ddc76a27c2ca1ec5150  -') || exit 1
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

## Reuse the existing cluster image

Zaros keeps the image export at `~/rsi-asi-library/runtime/image-export/image.tar.zst` with its companion `SHA256SUMS`. The archive is 10,916,918,780 bytes, with SHA-256 `e3e87b5fa4c1a489b6b05527d27eb2a1f7a9a01b4abf82cfbac4c47b7fa2ee17`. A new worker can copy the two files from Zaros over its registered fabric SSH connection, then run the following in the directory holding them.

```bash
sha256sum -c SHA256SUMS
set -o pipefail
zstd -dc image.tar.zst | docker image load
docker image inspect --format '{{.Id}} {{.Architecture}}' neuralese-pytorch-hf:tf4576-v2
```

For a worker with its own NVMe, copy the project’s `environment/`, `lab/`, `models/`, `runtime/venv/`, `runtime/model-files.json`, and `runtime/fixture-checksums.sha256` at the same relative paths. Preserve venv symlinks and use the same container mount point, `/lab`. The scripts and task files can be checked from the worker’s project root with `sha256sum -c runtime/fixture-checksums.sha256`. The offline readiness check rehashes the model bytes on each node.

## Offline readiness check

The following command reads the staged files, exercises BF16 CUDA matrix multiplication on the GB10, loads all weights onto the GPU and attaches rank-16 adapters to the query and value projections. It prints the package versions and counts the trainable parameters. It opens no service and produces no model generations, weight updates or checkpoint files. The read-only mount protects the staged inputs during the check. [Verification script](environment/verify_setup.py)

```bash
docker run "${lab_args[@]}" "${lab_ro[@]}" --network none --gpus all \
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e PYTHONDONTWRITEBYTECODE=1 \
  --entrypoint /lab/runtime/venv/bin/python "$lab_image" /lab/environment/verify_setup.py
```
