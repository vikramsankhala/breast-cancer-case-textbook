# ADR 0001: Rank patients with a penalised Cox model

- **Status:** accepted
- **Context:** We have about 1,100 patients and half of them are censored. The score is the C-index, which only looks at order.
- **Decision:** Use a penalised Cox model as the first model in production.
- **Why:** It uses censored patients correctly, trains in seconds, and a clinician can read its coefficients.
- **Consequences:** It misses curved effects unless we add features for them. We accept that until a challenger beats it by more than seed noise.
- **Alternatives:** Gradient boosted Cox (more tuning, similar score), a deep network (too few patients).
