"""Check offline model loading and adapter attachment. Produces no model outputs."""

import hashlib
import json
from importlib.metadata import version

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTTrainer

from stage_model import MANIFEST_PATH, MODEL_PATH, REPO, REVISION


def main():
    manifest = json.loads(MANIFEST_PATH.read_text())
    assert (manifest["repository"], manifest["revision"]) == (REPO, REVISION)
    for name, record in manifest["files"].items():
        path = MODEL_PATH / name
        assert path.stat().st_size == record["bytes"], name
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == record["sha256"], name
    assert torch.cuda.get_device_capability() == (12, 1)
    assert torch.cuda.is_bf16_supported()
    sample = torch.ones((8, 8), device="cuda", dtype=torch.bfloat16)
    assert (sample @ sample)[0, 0].item() == 8
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True, trust_remote_code=False)
    assert tokenizer.chat_template and tokenizer.eos_token_id is not None
    probe = "def identity(x): return x"
    assert tokenizer.decode(tokenizer.encode(probe, add_special_tokens=False)) == probe
    assert tokenizer.apply_chat_template([{"role": "user", "content": probe}], tokenize=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH, dtype=torch.bfloat16, device_map={"": "cuda:0"},
        local_files_only=True, trust_remote_code=False,
    )
    assert model.config.model_type == "qwen2"
    assert all(p.is_cuda and p.dtype == torch.bfloat16 for p in model.parameters())
    base_count = sum(p.numel() for p in model.parameters())
    model = get_peft_model(model, LoraConfig(
        r=16, lora_alpha=32, target_modules=["q_proj", "v_proj"],
        bias="none", task_type="CAUSAL_LM",
    ))
    trainable = {name: p for name, p in model.named_parameters() if p.requires_grad}
    assert trainable and all("lora_" in name and p.is_cuda for name, p in trainable.items())
    packages = {name: version(name) for name in
                ["transformers", "peft", "trl", "datasets", "accelerate", "huggingface-hub", "safetensors"]}
    print(json.dumps({
        "revision": REVISION, "gpu": torch.cuda.get_device_name(), "cuda": torch.version.cuda,
        "torch": torch.__version__, "packages": packages, "trainer_import": SFTTrainer.__name__,
        "checkpoint_parameters": base_count, "trainable_adapter_parameters": sum(p.numel() for p in trainable.values()),
        "tokenizer": type(tokenizer).__name__, "eos_token_id": tokenizer.eos_token_id,
        "peak_pytorch_allocated_mib": round(torch.cuda.max_memory_allocated() / 1024**2),
    }, indent=2))


if __name__ == "__main__":
    main()
