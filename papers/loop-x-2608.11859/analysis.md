# [Small-Scale Experiments: Are We There Yet?](https://arxiv.org/abs/2608.11859v2)

Lourie, Nicholas, Cho, Kyunghyun, Ullrich, Karen and colleagues. First submitted 2026/08/12. Reviewed 2608.11859v2, 40 pages. [Versioned PDF](https://arxiv.org/pdf/2608.11859v2)

**Finding.** Fitting scaling laws at 4M–34M parameters required careful hyperparameter tuning. The study validated at 67M–134M and tested at 268M; small experiments recovered the larger-scale preference for pre-normalization.

**Evidence.** §3, p. 3, small-scale sensitivity study, p. 6, and the normalization study in §5.3. Learning-rate and other recipe choices can reorder small runs. The authors distinguish fitting a small-scale frontier from drawing a reliable extrapolation.

**Interpretation for the lab.** A single learning rate can accidentally favor the baseline or its challenger. Give both a small symmetric tuning budget and explicitly test rank stability before requesting the rack.
