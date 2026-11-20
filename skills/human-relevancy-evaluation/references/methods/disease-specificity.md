# Disease specificity

Claim: a human-derived feature set is specific to the target disease relative to other human diseases. The human comparison licenses human disease association; applying the frozen panel to the model is a separate descriptive measurement and does not make the model disease-specific.

## Design the human comparison

Compare the target project with every available non-target project, not one illustrative cancer. Exclude both target projects from the control set when the target has related projects, so neither serves as a negative comparator for the other.

Fix the positive direction before computing: a higher within-sample feature rank in the target is positive. Use AUROC with ties worth one half. Report the macro AUROC, which gives each comparator project equal weight, the minimum AUROC, its project and patient count, and every per-project AUROC for selected features.

A high macro AUROC means the feature separates the target from the comparator panel. It does not establish normal-tissue specificity, malignant-cell specificity or a mechanism.

## Select and freeze panels

Select on training patients only. Order candidate features by macro AUROC descending, then minimum AUROC descending, then a stable group ID. Freeze the identities before examining test patients or any model value.

Choose the primary panel size before selection and run smaller and larger sizes as sensitivities. A panel size is an exploratory measurement choice, not a discovery or FDR threshold. Do not select features using model abundance, fly–human agreement or the desired cancer ranking.

## Evaluate

Evaluate the frozen panel on the existing test patients. State that the split has been reused in earlier analyses; it is an internal assessment, not external or untouched validation. Repeat with the supported-member or other accepted sensitivity representation, keeping the same frozen panel.

Attach model scores only after the human selection is frozen. Report model series separately and do not rerank or select families using those scores. The model comparison is descriptive.

## Checks

- Recompute every per-project AUROC, the macro average, tie handling and the minimum.
- Verify target and control membership, patient counts and exact patient alignment.
- Confirm the frozen selection matches the training-only ordering and does not use test or model values.
- Reproduce the panel scores for every specimen and both representations.
- Run tie, constant and shuffled-metadata fixtures; verify the direction and that shuffled metadata destroy the signal.
- Confirm upstream family, program and mapping outputs are unchanged.

## Reading

| Pattern | Supported reading |
| --- | --- |
| High macro AUROC with a high minimum | The feature set separates the target from the comparator panel |
| High macro AUROC but a low minimum against one project | The association is not specific to the target |
| Panel separates human glioma but model scores are low or flat | Human association is established; model resemblance is not |
| Panel selection changes with panel size | The feature set is exploratory and size-dependent |

Name the target, comparator set, selection split, panel size and hold-out status in every claim. Do not call a panel a biomarker, a diagnostic classifier or a model-specific disease signature.
