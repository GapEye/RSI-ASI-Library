# [Quality over Quantity: Diversity-Aware Data Selection for Efficient Verilog Code Generation](https://arxiv.org/abs/2609.22765v1)

Yiheng Shen, Wei Zheng, Xiao Wei, Hao Shen, Xiang Chen, Guang Yang. First submitted 2026-09-19. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2609.22765v1) · [Versioned arXiv record](https://arxiv.org/abs/2609.22765v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** VeriSelector first tests generated Verilog, then combines alignment scores with text and structural features including syntax, control flow and netlists to sample a diverse training subset. For CodeLlama-7B on ResBench, pass@1 rises from 35.71% on full data to 46.43% on selected data. On RTLLM pass@10 falls from 44% to 42%, even as pass@1 rises from 26% to 30%. The evaluated settings retain about one-fifth to one-quarter of examples. [Table 3, p. 9, and Table 4, p. 10](https://arxiv.org/pdf/2609.22765v1#page=9)

**Limit and lab test.** Verilog testbenches and circuit structure are domain-specific and the subset changes training time. For PyTorch, define structures such as reduction, broadcasting and cache update, verify reference behavior, and compare a stratified subset against a random passing subset at both equal unique examples and equal training tokens.

**Chinese source.** In translation, the first author’s institution describes two stages. Simulation checks functionality and a difficulty score filters instruction–code mismatches. A separate clustering stage combines 109 hardware-structure features with text embeddings to retain structural variety. [Nantong teacher-training college announcement in Chinese, 14 October 2026](https://www.ntnc.edu.cn/2026/1014/c879a42903/page.htm)
