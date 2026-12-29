| Stage | What happened |
|---|---|
| **Case framing** | Defined the ranking question: who progresses first? |
| **Data exploration** | Checked patients, events, censoring, missingness, duplicates. |
| **Section 4.1** | Built baseline-only honest features. |
| **Modelling** | Tried Cox, CoxBoost, XGBoost Cox, XGBoost AFT. |
| **Ensemble** | Combined complementary models; OOF 0.6246. |
| **Section 4.2 v1** | Trajectory features proposed; audit found vacuous. |
| **Section 4.2 v2** | Audit fixed; all 13,938 rows checked, none after day 99; gain +0.001. |
| **Rejections** | AFT addition and Section 4.2 documented as rejected. |
| **Awaiting a rerun** | XGBoost Cox. Its scores are not valid, because censored patients were labelled as progressed. |
| **Submission** | Revised submission scored **0.67** public. Section 4.1 only. |
| **Textbook** | This case-based study guide records the full story. |
| **Second edition** | Corrected against the competition data. Engineering chapters and tested code added. |