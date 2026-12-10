"""Candidate-side CPU runner: accepts only the tensors in a challenge file."""

import argparse
import importlib.util
import json
from pathlib import Path

import torch


def evaluate(function, cases):
    results = []
    for case in cases:
        args = [torch.tensor(case[name], dtype=torch.float64, requires_grad=True)
                for name in ("q", "k", "v")]
        probe = torch.tensor(case["probe"], dtype=torch.float64)
        try:
            originals = [tensor.detach().clone() for tensor in args]
            out = function(*args, case["window"])
            if not isinstance(out, torch.Tensor) or out.shape != probe.shape:
                raise ValueError("output shape")
            if out.dtype != probe.dtype or out.device != probe.device:
                raise ValueError("output dtype or device")
            if not all(torch.equal(x, old) for x, old in zip(args, originals)):
                raise ValueError("inputs changed")
            grads = torch.autograd.grad(out, args, grad_outputs=probe)
            values = dict(zip(("out", "dq", "dk", "dv"), (out, *grads)))
            if not all(x.isfinite().all() for x in values.values()):
                raise ValueError("nonfinite result")
            results.append({name: tensor.detach().tolist() for name, tensor in values.items()})
        except (RuntimeError, ValueError, TypeError) as error:
            results.append({"error": type(error).__name__ + ": " + str(error)[:160]})
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("responses", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    spec = importlib.util.spec_from_file_location("submitted_patch", args.candidate)
    if spec is None or spec.loader is None:
        parser.error("expected a Python candidate file")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    results = evaluate(module.attention, json.loads(args.inputs.read_text()))
    args.responses.write_text(json.dumps(results, allow_nan=False) + "\n")
