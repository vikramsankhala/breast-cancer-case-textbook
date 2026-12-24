# The task

Rank patients with advanced breast cancer by how soon their cancer is likely to get worse. Use their history and their first 99 days on ribociclib treatment. Higher predictions mean higher risk.

# The data

The training file has 1,146 patients. 606 of them (52.9%) progressed while being watched. The other 540 are censored. All training patients come from an observational registry.

# Censoring

A patient is censored when follow-up stopped before progression was seen. We know only that they were free of progression for at least that long. Censored does not mean cured.

# The score

The C-index looks at pairs of patients where we know who progressed first. It is the share of those pairs that the predictions put in the right order. A tie counts as half. The competition works out the C-index for registry patients and for trial patients, then averages the two.

# Leakage

Predictions are made on day 99. Any scan, visit or result from after day 99 must not be used, because nobody could know it at that moment.

# Domain shift

The model learns only from registry patients, but half of the score comes from clinical trial patients. Trial patients are chosen by strict rules and seen on a fixed schedule, so clues about record keeping may stop working.

# Dates

The competition started on 17 December 2026. The entry deadline is 11 March 2027. The final submission deadline is 18 March 2027 at 11:59 PM UTC.
