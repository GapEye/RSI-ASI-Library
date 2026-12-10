# [Linear Attention Architectures: Mechanisms, Trade-offs, and Cross-Layer Routing](https://arxiv.org/abs/2607.07953v1)

Cerruti, Tommaso, Rieder, Tim, Rowlands, George and colleagues. First submitted 2026/07/08. Reviewed 2607.07953v1, 20 pages. [Versioned PDF](https://arxiv.org/pdf/2607.07953v1)

**Finding.** At 350M parameters and 15B tokens, a hybrid Kimi Delta Attention model using Muon reached loss 2.273 at 70.9% of the throughput of the fastest entry. Pure Gated DeltaNet/AdamW was fastest with loss 2.433.

**Evidence.** Table 2, p. 12. The sweep varies optimizer, mixer and hybrid composition. Each configuration has one run. Matched DeltaNet comparisons also favor Muon on final loss.

**Interpretation for the lab.** Throughput measures training. Inference performance and seed variation need independent checks. Use separate fixed-token loss and time-to-quality comparisons before choosing a design for local deployment.
