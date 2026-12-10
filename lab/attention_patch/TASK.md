# Implement causal sliding-window grouped-query attention

Edit `candidate.py` to implement `attention(q, k, v, window)` in PyTorch. Inputs are floating-point tensors on the same device. Query shape is `[batch, query_heads, tokens, width]`. Keys and values have shape `[batch, kv_heads, tokens, width]`. All dimensions are positive, and `query_heads` is a multiple of `kv_heads`.

For query head `h`, select key/value head `h // (query_heads // kv_heads)`. At token `t`, attend to positions from `max(0, t - window + 1)` through `t` inclusive. Scale dot products by `1 / sqrt(width)`, apply softmax over the allowed positions and take the weighted sum of their values. Return one tensor shaped like `q`, of the same dtype and device. Preserve gradients for all inputs. Inputs may have one token or one key/value head. A window of one contains just the current token, and a window longer than the sequence covers all causal history.

Leave inputs unchanged. The function must be deterministic and operate entirely on its inputs. The starter already handles causal attention and contiguous head grouping. Its output diverges from the contract when distant past tokens should drop out of the window.
