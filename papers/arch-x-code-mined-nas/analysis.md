# [LLM as a Tool, Not an Agent: Code-Mined Tree Transformations for Neural Architecture Search](https://arxiv.org/abs/2604.16555v2)

Masakazu Yoshimura, Zitang Sun, Yuiko Sakuma, Junji Otsuka, Atsushi Irie, Takeshi Ohashi. First submitted 2026-04-17. Reviewed 2604.16555v2 dated 2026-10-19. [arXiv record](https://arxiv.org/abs/2604.16555v2) · [Versioned PDF](https://arxiv.org/pdf/2604.16555v2) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** LLMasTool mines reusable modules from source code, represents networks as trees and applies structured transformations. The LLM resolves local choices while an algorithm allocates search effort across transformation types.

**Finding.** In a one-epoch ImageNet-100 ablation starting from MobileNetV3, direct code generation reached 28.62% accuracy. Basic tree transformations reached 33.44%, and the full setup with repeated modules and hierarchical Thompson sampling reached 40.78% (Table 2, p. 8).

**Limits.** These are short-run vision scores. Changes to representation, operation set and search policy jointly produce the full result. The tree also determines which designs can be expressed.

**Lab implication.** Generate edits to a small typed module tree as a control for unified diffs. Compare compile rate and hidden functional tests before comparing learning curves.
