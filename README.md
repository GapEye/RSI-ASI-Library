# RSI–ASI research library

A working library for small labs studying how to use models to improve other models. Round 1 covers 100 recent arXiv papers. The initial proof of concept fine-tunes a small coder on changes to neural-network architectures and measures whether the resulting code improves a trained decoder per GPU-hour.

| Start here | Contents |
|---|---|
| [Master research document](MASTER.md) | Cross-paper findings, the strongest comparators, and a result from each of the 100 papers |
| [Experiments and compute budgets](EXPERIMENTS.md) | Four proposed experiments, matched controls, advancement criteria and a conditional B300 replication |
| [Hugging Face models and community methods](MODELS-AND-METHODS.md) | Seven checkpoint revisions, experimental roles, adapter recipes and efficiency trade-offs |
| [GB10 setup](SETUP.md) and [attention patch task](lab/attention_patch/README.md) | Node-local runtime, verification instructions and an executable starter benchmark |
| [Chinese-language research scan](sources/chinese-scan.md) | Original sources, English paraphrases and checks against primary papers |
| [Search record](sources/search.md) and [catalog](sources/catalog.tsv) | Search scope, inclusion decisions, paper versions, PDF URLs, page counts and SHA-256 checksums |

Each folder under `papers/` holds one analysis. Its first line links to the exact version reviewed. Downloaded PDFs are local to the checkout and ignored by Git. From a fresh clone, Python 3.11+ can restore the manuscripts to their individual folders and verify the bytes against the catalog.

```sh
python3 tools/restore_papers.py
python3 tools/restore_papers.py --check
```

The second command works offline. A checksum mismatch leaves an existing local file in place for inspection.
