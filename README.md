# RSI–ASI research library

A working library for small labs studying how to use models to improve other models. Round 1 covers 100 recent arXiv papers. The first pilot tested a 1.5B coder on architecture repairs. Its verified adapters improved four-attempt success, while the first-attempt interval reached zero. The next proposed test evaluates the released checkpoints on 128 independently authored repairs before spending compute on target decoders. [Pilot results](https://github.com/GapEye/rsi-architecture-experiments/blob/361865d852a5295aa06f57dd576ec19358f1b76e/results/E1-results.md)

| Start here | Contents |
|---|---|
| [Master research document](MASTER.md) | Cross-paper findings, the strongest comparators, and a result from each of the 100 papers |
| [Experiments and compute budgets](EXPERIMENTS.md) | Completed E0/E1, evaluation of the released checkpoints on new repairs, conditional E2 and E3, and criteria for B300 time |
| [Hugging Face models and community methods](MODELS-AND-METHODS.md) | Seven checkpoint revisions, experimental roles, adapter recipes and efficiency trade-offs |
| [RSI Infra coding benchmark](lab/rsi_infra/README.md) | Compare models on 25 exact programming tasks and five optimization problems spanning the five infrastructure areas described by DeepSeek |
| [GB10 setup](SETUP.md) and [attention patch task](lab/attention_patch/README.md) | Node-local runtime, verification instructions and an executable starter benchmark |
| [Chinese-language research scan](sources/chinese-scan.md) | Original sources, English paraphrases and checks against primary papers |
| [Search record](sources/search.md) and [catalog](sources/catalog.tsv) | Search scope, inclusion decisions, paper versions, PDF URLs, page counts and SHA-256 checksums |

Each folder under `papers/` holds one analysis. Its first line links to the exact version reviewed. Downloaded PDFs are local to the checkout and ignored by Git. From a fresh clone, Python 3.11+ can restore the manuscripts to their individual folders and verify the bytes against the catalog.

```sh
python3 tools/restore_papers.py
python3 tools/restore_papers.py --check
```

The second command works offline. A checksum mismatch leaves an existing local file in place for inspection.
