# [Self-WSP: Can Language Models Improve Themselves Through Weight-Space Programming?](https://arxiv.org/abs/2611.28833v1)

Ling, Guoming, Zhong, Shanshan, Zhang, Kaixuan and colleagues. First submitted 2026/11/21. Reviewed 2611.28833v1, 18 pages. [Versioned PDF](https://arxiv.org/pdf/2611.28833v1)

**Finding.** A 0.8B model reached 62.2% test accuracy on GSM8K from 11.8% through constrained self-edits. Random search sometimes produced comparable improvements.

**Evidence.** Table 1 and Fig. 2, pp. 2–3. A model selects tensor locations and edits from a restricted grammar. Validation gain selects programs for testing, and the model can continue editing a selected copy.

**Interpretation for the lab.** Large effects can reflect an existing capability made easier to elicit. Give a random sampler the same location grammar, number of trials and validation calls as the learned proposer. Assess coding separately.
