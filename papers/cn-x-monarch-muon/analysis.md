# [Monarch-Muon: Structure-Aware Muon for Fast and Memory-Efficient Pretraining](https://arxiv.org/abs/2610.17429v1)

Alexander Miasnikov, Ruslan Kabirov, Gleb Molodtsov, Dmitrii Vlashchuk, Vladimir Aletov, Nail Bashirov, Daniil Tikhonov, Maxim Krutikov, Aleksandr Shestakov, Aleksandr Beznosikov. First submitted 2026-10-12. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2610.17429v1) · [Versioned arXiv record](https://arxiv.org/abs/2610.17429v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** Monarch-Muon changes the model parameterization to structured matrix factors and updates each small block separately. At the size of a 6.89B dense reference, peak memory fell from 68.87 GB with dense Muon to 52.94 GB with the four-block version, and total step time fell from 2,986.9 to 1,638.6 ms. At 257M the structured version was slower end-to-end, 165.8 versus 146.5 ms, despite a cheaper optimizer step. [Table 2, p. 7, and Figure 2, p. 5](https://arxiv.org/pdf/2610.17429v1#page=7)

**Limit and lab test.** The systems measurements use an H100, and factorization alters the hypothesis class. This is a candidate edit for the architecture proposer. Compare dense and factored MLPs under both AdamW and Muon and measure the crossover on GB10 before budgeting around a speedup.
