-- One row per patient: latest ECOG by the cutoff day, and the change since the visit before.
WITH ranked AS (
    SELECT
        patient_id,
        day,
        ecog,
        ecog - LAG(ecog) OVER (PARTITION BY patient_id ORDER BY day) AS change,
        ROW_NUMBER() OVER (PARTITION BY patient_id ORDER BY day DESC) AS newest
    FROM ecog_visit
    WHERE day <= :cutoff
)
SELECT p.patient_id, p.study_type, r.day AS last_day, r.ecog, r.change
FROM patient AS p
LEFT JOIN ranked AS r ON r.patient_id = p.patient_id AND r.newest = 1
ORDER BY p.patient_id
