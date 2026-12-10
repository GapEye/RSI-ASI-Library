# [MLEvolve: A Self-Evolving Framework for Automated Machine Learning Algorithm Discovery](https://arxiv.org/abs/2606.06473v2)

Shangheng Du and colleagues. First submitted 2026-06-04. Reviewed 2606.06473v2 dated 2026-10-22. [arXiv record](https://arxiv.org/abs/2606.06473v2) · [Versioned PDF](https://arxiv.org/pdf/2606.06473v2) · [Version license](http://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method.** MLEvolve combines graph search with references across branches, retrospective memory and separate planning and code-generation modes. This permits later solutions to reuse work from a different branch of the same search.

**Finding.** In the 12-hour setting using Gemini-3.1-Pro-preview, the reported any-medal rate was 65.3 ± 0.8% on the full 75-task MLE-Bench, with 100% valid submissions (Table 1, p. 10, three runs). Component ablations on 22 easier tasks appear in Table 3 (p. 11).

**Limits.** The methods in the main table vary in backbone and runtime. Graph and memory improvements are properties of the inference harness. They do not directly quantify checkpoint learning.

**Lab implication.** Keep the harness fixed for the SFT experiment. Later compare retrieval of sibling failure traces to parent-only history at the same number of training attempts.
