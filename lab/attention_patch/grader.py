"""Trusted CPU grader for the sliding-window GQA task."""

import argparse
import hmac
import json
import random
from pathlib import Path

import torch

from runner import evaluate


def oracle(q, k, v, window):
    """Independent definition, slicing each KV head and time interval explicitly."""
    group = q.size(1) // k.size(1)
    heads = []
    for head in range(q.size(1)):
        steps = []
        for t in range(q.size(2)):
            span = slice(max(0, t + 1 - window), t + 1)
            scores = (q[:, head, t, None, :] * k[:, head // group, span]).sum(-1)
            weights = (scores / q.size(-1) ** 0.5).softmax(dim=-1)
            steps.append((weights[..., None] * v[:, head // group, span]).sum(dim=1))
        heads.append(torch.stack(steps, dim=1))
    return torch.stack(heads, dim=1)


def challenge(split, key):
    """Fixed public fixtures and reproducible secret-keyed evaluation draws."""
    domains = {"train": 0, "dev": 1, "heldout": 2}
    digest = hmac.digest(key, f"window-gqa-v1/{split}".encode(), "sha256")
    seed = (int.from_bytes(digest[:8], "big") >> 2) * 4 + domains[split]
    gen = torch.Generator().manual_seed(seed)
    rng = random.Random(seed)
    # B, Hq, Hkv, T, D, W. Fixed cases cover boundary behavior in every split.
    shapes = [(1, 1, 1, 1, 3, 1), (2, 4, 2, 7, 5, 1), (1, 6, 2, 6, 3, 3),
              (2, 4, 1, 5, 4, 8), (1, 3, 3, 6, 2, 2)]
    for _ in range(4):
        kv, t = rng.randint(1, 3), rng.randint(3, 10)
        shapes.append((rng.randint(1, 2), kv * rng.randint(1, 4), kv, t,
                       rng.randint(2, 8), rng.randint(1, t + 1)))
    cases, pairs = [], []
    for b, h, kv, t, d, window in shapes:
        tensors = {name: torch.randn((b, heads, t, d), generator=gen, dtype=torch.float64)
                   for name, heads in (("q", h), ("k", kv), ("v", kv), ("probe", h))}
        def add():
            cases.append({"window": window, **{k: v.tolist() for k, v in tensors.items()}})
        add()
        if t > 1:
            cut = rng.randrange(1, t)
            for name in ("q", "k", "v"):
                suffix = tensors[name][:, :, cut:]
                suffix.copy_(torch.randn(suffix.shape, generator=gen, dtype=suffix.dtype))
            pairs.append((len(cases) - 1, len(cases), cut))
            add()
    return cases, pairs


def score(responses, cases, pairs):
    if not isinstance(responses, list) or len(responses) != len(cases):
        return ["incomplete response set"]
    expected = evaluate(oracle, cases)
    failures = []
    outputs = {}
    for i, (row, reference) in enumerate(zip(responses, expected)):
        if "error" in reference:
            raise RuntimeError(f"oracle failed on case {i}: {reference['error']}")
        if not isinstance(row, dict) or set(row) != set(reference):
            failures.append(f"case {i}: missing output or gradient")
            continue
        for field in reference:
            try:
                actual = torch.tensor(row[field], dtype=torch.float64)
                target = torch.tensor(reference[field], dtype=torch.float64)
                if actual.shape != target.shape or not torch.isfinite(actual).all():
                    raise ValueError
                if field == "out":
                    outputs[i] = actual
                torch.testing.assert_close(actual, target, rtol=1e-7, atol=1e-9)
            except (TypeError, ValueError, RuntimeError, AssertionError):
                failures.append(f"case {i}: {field} mismatch")
    for first, second, cut in pairs:
        if first in outputs and second in outputs:
            if not torch.allclose(outputs[first][:, :, :cut], outputs[second][:, :, :cut],
                                  rtol=1e-9, atol=1e-11):
                failures.append(f"case {first}: future-token dependence")
    return failures


def self_test():
    import torch.nn.functional as F
    def vectorized(q, k, v, window, *, causal=True, grouped=True):
        heads, t = q.size(1), q.size(2)
        idx = torch.arange(heads)
        idx = idx // (heads // k.size(1)) if grouped else idx % k.size(1)
        ticks = torch.arange(t)
        delta = ticks[:, None] - ticks[None, :]
        mask = delta < window
        if causal:
            mask &= delta >= 0
        return F.scaled_dot_product_attention(q, k[:, idx], v[:, idx], attn_mask=mask)

    cases, pairs = challenge("dev", b"window-gqa-public-v1")
    correct = evaluate(vectorized, cases)
    if score(correct, cases, pairs):
        raise RuntimeError("valid implementation rejected")
    mutants = {
        "future attention": lambda q,k,v,w: vectorized(q,k,v,w,causal=False),
        "unbounded past": lambda q,k,v,w: vectorized(q,k,v,q.size(2)),
        "interleaved KV heads": lambda q,k,v,w: vectorized(q,k,v,w,grouped=False),
        "detached output": lambda q,k,v,w: vectorized(q,k,v,w).detach(),
        "wrong shape": lambda q,k,v,w: vectorized(q,k,v,w)[..., :1],
        "nonfinite output": lambda q,k,v,w: vectorized(q,k,v,w) * float("nan"),
    }
    for name, mutant in mutants.items():
        failures = score(evaluate(mutant, cases), cases, pairs)
        if not failures:
            raise RuntimeError(f"mutant incorrectly passed: {name}")
        if name == "future attention" and not any("future-token" in f for f in failures):
            raise RuntimeError("future-token perturbation failed to detect leakage")
    print(f"PASS: independent implementations agree, {len(mutants)} mutants rejected")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_subparsers(dest="mode", required=True)
    mode.add_parser("self-test")
    for name in ("emit", "score"):
        cli = mode.add_parser(name)
        cli.add_argument("split", choices=("train", "dev", "heldout"))
        cli.add_argument("path", type=Path)
        cli.add_argument("--key-file", type=Path)
    args = p.parse_args()
    torch.set_num_threads(1)
    if args.mode == "self-test":
        self_test()
        return 0
    key = b"window-gqa-public-v1"
    if args.split == "heldout":
        if args.key_file is None:
            p.error("heldout requires --key-file with 32 private random bytes")
        key = args.key_file.read_bytes()
        if len(key) != 32:
            p.error("the heldout key must be exactly 32 bytes")
    elif args.key_file is not None:
        p.error("train and dev use fixed public fixtures")
    cases, pairs = challenge(args.split, key)
    if args.mode == "emit":
        args.path.write_text(json.dumps(cases) + "\n")
        return 0
    failures = score(json.loads(args.path.read_text()), cases, pairs)
    print(json.dumps({"passed": not failures, "cases": len(cases),
                      "causality_pairs": len(pairs), "failures": failures}))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
