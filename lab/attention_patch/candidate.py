"""Patch this baseline to meet TASK.md. It currently attends to all causal history."""

import torch.nn.functional as F


def attention(q, k, v, window):
    repeats = q.size(1) // k.size(1)
    keys = k.repeat_interleave(repeats, dim=1)
    values = v.repeat_interleave(repeats, dim=1)
    return F.scaled_dot_product_attention(q, keys, values, is_causal=True)
