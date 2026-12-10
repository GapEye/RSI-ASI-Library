# [Towards Code-Oriented LM Embeddings for Surrogate-Assisted Neural Architecture Search](https://arxiv.org/abs/2605.15649v1)

Pranav Somu, Advay Balakrishnan, Stepan Kravtsov, Aaron McDaniel, Jason Zutty. First submitted 2026-05-15. Reviewed 2605.15649v1 dated 2026-05-15. [arXiv record](https://arxiv.org/abs/2605.15649v1) · [Versioned PDF](https://arxiv.org/pdf/2605.15649v1) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** A frozen code encoder embeds PyTorch source and a lightweight learned surrogate ranks candidate architectures. The paper compares code strings to tree encodings and tests ranking-oriented losses on tabulated search spaces.

**Finding.** With CodeLlama-Python-7B and 2,553 labeled einspace designs, PyTorch source yielded average Kendall’s tau of 0.817 versus 0.804 for a derivation-tree string. At 14 examples the scores were 0.508 and 0.493 (Table 5, p. 6).

**Limits.** These are within-space cross-validation results. At small label counts the advantage varies by encoder. A learned ranking may not transfer to new operators or longer language-model training.

**Lab implication.** Only add a surrogate after collecting paired short and long runs. Test ranking on withheld families and measure how often it discards the later best candidates.
