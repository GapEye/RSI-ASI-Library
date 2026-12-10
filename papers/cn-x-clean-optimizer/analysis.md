# [Clean: Second-order LLM Training at Linear Memory Cost via Nyström Sketching](https://arxiv.org/abs/2610.04204v1)

Beheshteh T. Rakhshan, Sahar Rajabi, Maziar Sargordi, Shikai Fang, Guillaume Rabusseau, Sirisha Rambhatla. First submitted 2026-10-03. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2610.04204v1) · [Versioned arXiv record](https://arxiv.org/abs/2610.04204v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** Clean approximates SOAP’s two curvature preconditioners with Nyström sketches and retains an update outside the sketched subspace. In 1.3B pretraining, validation perplexity was 11.65 for Clean, 11.52 for SOAP and 12.12 for AdamW. Optimizer-state memory was 4.48G, 13.62G and 5.11G, respectively. Quantized Q-Clean used 1.28G for optimizer state but reached perplexity 12.10. [Table 3, p. 9](https://arxiv.org/pdf/2610.04204v1#page=9)

**Limit and lab test.** The point estimates concern pretraining a Llama architecture and optimizer state is only one part of peak memory. Try this on child-model training only after optimizer state appears in a local memory profile. Hold data, update count and model constant and measure time to a chosen validation loss.
