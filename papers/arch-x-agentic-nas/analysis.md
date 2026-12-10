# [Agentic Neural Architecture Search](https://arxiv.org/abs/2607.07984v2)

Seokhoon Jeong, Mijung Kim, Taehwan Kim. First submitted 2026-07-08. Reviewed 2607.07984v2 dated 2026-11-16. [arXiv record](https://arxiv.org/abs/2607.07984v2) · [Versioned PDF](https://arxiv.org/pdf/2607.07984v2) · [Version license](http://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method.** AgentNAS first uses an LLM to find a task-specific seed, then constructs a search space with replaceable slots and applies conventional NAS to combinations. The authors test the contribution of the initial architecture and its training recipe separately.

**Finding.** On CIFARTile the test error fell from 69.64% for the first design to 57.23% with recipe tuning alone and 11.20% with joint architecture and recipe search, both at 160 evaluations. On Language the recipe-only result was better on the reported metric (Table 4, p. 7).

**Limits.** Table 4 uses specific tasks and seeds. Several improvements involve changing the recipe. Transfer depends on the chosen initial architecture and the slots exposed to search.

**Lab implication.** Compare recipe-only, architecture-only and joint changes from the same parent. A fair classical baseline can search the coder’s own proposed slots.
