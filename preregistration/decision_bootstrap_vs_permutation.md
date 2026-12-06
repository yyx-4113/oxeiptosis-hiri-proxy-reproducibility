# Analysis decision: bootstrap/permutation precedence (2026-12-06)

This note records a decision rule that is NOT in the frozen preregistration
files. It does not alter any hypothesis, endpoint, grouping or decision
threshold. It is provided so that the manuscript does not misdescribe the rule
as preregistered.

## Rule

For any contrast with defensible label exchangeability, inference (significance
and the supported/not-supported decision) is governed by the exact or Monte
Carlo permutation p-value and its Benjamini–Hochberg q-value. Percentile
bootstrap intervals are reported for effect-size estimation only.

## Reason

With n=3 per group, percentile bootstrap coverage is unreliable: a bootstrap
interval may exclude zero while the exact permutation p-value is large (in this
study, the H1 z_Aifm1 secondary endpoint had a bootstrap CI excluding zero but
exact p=0.585, q=0.715). The permutation test conditions on the randomisation
that actually generated the labels and is therefore the appropriate basis for
inference here.

## Status

This is a documented analysis decision made during audit, not a preregistered
rule. It was applied uniformly to all streams. It changed no supported/not-
supported decision: every hypothesis judged non-significant by permutation was
also non-significant under the frozen preregistered thresholds.
