# [LLMForge: Multi-Backend Hardware-Aware Neural Architecture Search with Infinite-Head Attention for Edge Language Models](https://arxiv.org/abs/2605.17653v2)

Xinting Jiang, Junyi Luo, Ruichen Qi, Quan Cheng, Kauna Lei, Ben Laurie, Gregory Kielian, Mehdi Saligane. First submitted 2026-05-17. Reviewed 2605.17653v2 dated 2026-12-07. [arXiv record](https://arxiv.org/abs/2605.17653v2) · [Versioned PDF](https://arxiv.org/pdf/2605.17653v2) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** LLMForge converts a pretrained model into a weight-sharing supernet. Its search varies query-head count, query/key and value widths, KV grouping and MLP width. Hardware backends supply measured or modeled energy and latency.

**Finding.** Across eight model–accelerator settings, the median modeled energy saving against uniform scaling was 8.4% at matched supernet validation loss. Physical H100 decode measurements showed 4.0–8.9% energy reductions depending on setting (§3, Figs. 5–6 and Table 1, pp. 6–7).

**Limits.** Uniform scaling is a specific baseline. Energy estimates are platform-specific and shared weights can distort rankings. This study evaluates an architecture search space and does not fine-tune a coding agent.

**Lab implication.** Use a limited set of shape-valid head or MLP width changes as architecture tasks. Include uniform scaling as a control and recheck finalists with independent target training and GB10 measurements.
