# Does Reference Diversity Lead to More Diverse Corrections?
### A Study of LoRA Fine-Tuning for Grammatical Error Correction

**Wei Ren** | Independent research project | December 2026–present

**Status:** Work in progress. Training, generation and quantitative diversity analysis have been completed. Human evaluation and reference-quality verification remain ongoing. This repository is a research portfolio snapshot, not a published paper or a fully reproducible release.

## Research questions

1. Does training with multiple reference corrections affect the linguistic diversity of the corrections generated for the same L2 learner sentence?
2. How does single-reference versus multi-reference training relate to correction quality, including error correction, grammatical correctness, meaning preservation and revision scope?

The project extends my earlier research on linguistic homogenization in AI-mediated L2 writing, shifting from observing model outputs to experimentally varying the training references.

## Experimental design

The starting model is Qwen3-4B-Instruct-2507.

| Condition | Training sources | Reference pairs | Epochs (main experiment) | Parameter updates | Training seeds |
|---|---:|---:|---:|---:|---|
| Baseline | — | — | — | — | — |
| SR-LoRA | 160 | 160 | 6 | 120 | 42, 43, 44 |
| MR-LoRA | 160 | 480 | 2 | 120 | 42, 43, 44 |

Both fine-tuning conditions use the same source sentences. SR uses one of the three MR references per source. Each run presents 960 source-reference pairs in total, with 120 optimizer updates. Validation uses 25 separate sentences and the same fixed reference in both conditions. The test set contains 100 held-out learner sentences. The baseline and six fine-tuned model versions generate ten outputs per test sentence: 7,000 outputs in all.

The data originate from English learner writing; reference construction was AI-assisted. Upload-source groups were used as a proxy for source separation, not as verified unique student IDs.

## Preliminary quantitative findings

The following values are from the archived main-experiment summary files. Means are computed across test sentences, with fine-tuned results aggregated across training seeds.

| Metric | Baseline | SR-LoRA | MR-LoRA |
|---|---:|---:|---:|
| Unique output rate | 0.1470 | 0.3910 | 0.4353 |
| Mean pairwise Jaccard distance | 0.0311 | 0.1464 | 0.1604 |
| Mean pairwise BERTScore F1 (outputs for the same input) | 0.997886 | 0.991647 | 0.990193 |

For MR versus SR, the mean Jaccard distance increased by 0.013944 (Holm-adjusted p = .018141), and the unique output rate increased by 4.43 percentage points (adjusted p = .000525). Pairwise BERTScore F1 was slightly lower (difference = −0.001454; adjusted p = .000185). These results describe variation among generated outputs, not their accuracy or fidelity to the original learner sentence. The BERTScore results underwent a separate partial reproduction check; the original diagnostic artifacts are not included in this snapshot.

The direction of differences was consistent in a sensitivity analysis over 27 test upload-source groups. These groups are not verified independent learners; the analysis is exploratory.

## Repository contents

- [results/](results/): archived, unmodified aggregate CSV results (condition and seed summaries, paired statistical comparisons, source-group sensitivity analysis and BERTScore summary).
- [scripts/prepare_data.py](scripts/prepare_data.py): original data preparation script from the data archive. Its private input tables are not included. This script concerns data preparation, not execution of the main training runs.
- [documentation/dataset_checks.json](documentation/dataset_checks.json): counts, archived file hashes and checks independently repeated against the archived training data.

The exact main-experiment training, generation and analysis scripts are not yet included in this snapshot. They will be archived separately once recovered and checked against the final run settings.

## Data availability and current limitations

Learner sentences, handwritten essays, model outputs that may reproduce learner wording, individual ratings and working source records are not distributed in this public snapshot. The student data archive requires privacy, consent and source-verification review before public sharing.

The sample is small and topic-concentrated. Training references were AI-assisted, complete item-level approval and verification against handwritten originals are not documented, and a post-training reference audit cannot fully exclude reference-generator style effects. Human assessment of correction quality is ongoing; no final quality claim is made here. The fixed single-reference validation objective may favor a particular expression. This project does not establish that diverse training references universally improve correction quality.

## Related publication

Ren, W. (2026). Human–AI Interaction in L2 Writing Support: Homogenization in LLM Revisions of Learner Errors. *Journal of Humanities, Arts and Social Science, 10*(7), 747–756. DOI: 10.26855/jhass.2026.07.001.

Contact: veraren0503@gmail.com
