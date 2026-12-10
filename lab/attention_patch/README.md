# Attention patch starter

This is one architecture-implementation task. A submission replaces an ordinary causal grouped-query attention function with its sliding-window counterpart. Give the coder only [the task](TASK.md) and [the starter](candidate.py). Keep the oracle, self-test implementations and held-out responses in the evaluator workspace.

## Controller or Zaros preparation

Run from this directory with Python and PyTorch installed. The self-test runs on CPU with one thread and `float64`. It compares a loop-based reference to a separate vectorized implementation and rejects six known incorrect patches. It needs no checkpoint, dataset or GPU.

```sh
python grader.py self-test
```

## Public development check

The same commands work for `train` and `dev`. The starter should fail the short-window cases. Substitute the submitted file's path for `candidate.py` to grade a patch.

```sh
work=$(mktemp -d)
python grader.py emit dev "$work/inputs.json"
python runner.py candidate.py "$work/inputs.json" "$work/responses.json"
python grader.py score dev "$work/responses.json"
```

The scorer returns zero on pass and one on mismatch. Every case must match the reference output and all three gradients under a random upstream gradient. Paired cases perturb future inputs and check the invariance of earlier outputs. Fixtures cover single-token, single-head, grouped-head, unit-window and longer-than-sequence windows, plus additional generated shapes.

## Held-out grading

Create the key once in an evaluator-owned directory outside the checkout. Preserve it for paired comparisons against the same hidden fixtures. This example creates a new directory with private permissions.

```sh
private=$(mktemp -d)
(umask 077 && openssl rand 32 > "$private/key")
python grader.py emit heldout "$private/challenge.json" --key-file "$private/key"
```

Run the frozen candidate with `runner.py` and a copy of the challenge in an isolated, resource-limited process. Only the challenge and the runner belong on the candidate side alongside the frozen submission. Return its responses to the evaluator, then score them.

```sh
python grader.py score heldout "$private/responses.json" --key-file "$private/key"
```

The evaluator regenerates expected outputs from the key. It never imports submission code. The runner imports the candidate, so run it outside the trusted evaluator account for model-written patches. Keep held-out inputs, responses, diagnostics and the key away from the coder and training dataset. Reserve them for locked checkpoints. Record the repository revision, CPU PyTorch version and candidate hash for replay, since tensor generation can vary between runtime versions.

Each split has a distinct seed domain. All splits use the same attention contract, so success measures fresh-input correctness within this family. Claims about transfer to new architecture families require additional independently authored tasks. This starter measures functional correctness. Empirical model quality, memory and timing need separate trials.
