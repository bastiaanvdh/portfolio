-- Hoeveel klanten blijven er na elke stap over?
CREATE OR REPLACE VIEW Campaign.funnel AS
SELECT 1 AS stap, '1. Alle klanten' AS fase, COUNT(*) AS klanten
FROM Campaign.customers
UNION ALL
SELECT 2, '2. Met consent', COUNTIF(consent = 1)
FROM Campaign.customers
UNION ALL
SELECT 3, '3. Niet te vaak benaderd', COUNTIF(consent = 1 AND other_comms_7d <= 3)
FROM Campaign.customers
UNION ALL
SELECT 4, '4. Toont interesse', COUNTIF(
  consent = 1 AND other_comms_7d <= 3 AND (
       (has_email = 1 AND (email_open_rate >= 0.30 OR email_click_rate >= 0.05))
    OR (has_email = 0 AND pre_sessions_30d >= 3)))
FROM Campaign.customers
UNION ALL
SELECT 5, '5. In een segment', COUNT(*)
FROM Campaign.audience;
