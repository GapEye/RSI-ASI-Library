"""Fetch the pinned public Qwen weights and verify their upstream file digests."""

import hashlib
import json
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download


REPO = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
REVISION = "2e1fd397ee46e1388853d2af2c993145b0f1098a"
MODEL_PATH = Path("/lab/models") / REPO.split("/")[-1] / REVISION
MANIFEST_PATH = Path("/lab/runtime/model-files.json")


def main():
    info = HfApi().model_info(REPO, revision=REVISION, files_metadata=True, token=False)
    if info.sha != REVISION:
        raise RuntimeError(f"Unexpected Hub revision {info.sha}")
    files = [
        item for item in info.siblings
        if item.rfilename.endswith((".json", ".txt", ".safetensors"))
        or item.rfilename in {"LICENSE", "README.md"}
    ]
    if not any(item.rfilename.endswith(".safetensors") for item in files):
        raise RuntimeError("Missing model weights in upstream manifest")

    snapshot_download(
        repo_id=REPO, revision=REVISION, local_dir=str(MODEL_PATH),
        allow_patterns=[item.rfilename for item in files], token=False, max_workers=3,
    )
    manifest = {}
    for item in files:
        path = MODEL_PATH / item.rfilename
        size = path.stat().st_size
        if size != item.size:
            raise RuntimeError(f"File size mismatch for {path.name}")
        sha = hashlib.sha256()
        git_blob = hashlib.sha1(f"blob {size}\0".encode())
        with path.open("rb") as stream:
            while chunk := stream.read(8 * 1024**2):
                sha.update(chunk)
                if item.lfs is None:
                    git_blob.update(chunk)
        actual, expected = (sha.hexdigest(), item.lfs.sha256) if item.lfs else (git_blob.hexdigest(), item.blob_id)
        if actual != expected:
            raise RuntimeError(f"Upstream digest mismatch for {path.name}")
        manifest[item.rfilename] = {"bytes": size, "sha256": sha.hexdigest()}
    record = {"repository": REPO, "revision": info.sha, "files": manifest}
    temporary = MANIFEST_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    temporary.replace(MANIFEST_PATH)
    print(f"Verified {len(files)} files from {REPO}@{info.sha}")


if __name__ == "__main__":
    main()
