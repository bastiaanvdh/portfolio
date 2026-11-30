-- Doelgroep: eerst poorten, dan segmenten, dan een vaste controlegroep.
-- De drempels zijn startwaarden, bedoeld om later te toetsen.
CREATE OR REPLACE VIEW Campaign.audience AS
WITH gated AS (
  SELECT *
  FROM Campaign.customers
  WHERE consent = 1                         -- toestemming
    AND other_comms_7d <= 3                 -- niet te vaak benaderd
    AND (                                   -- toont interesse
         (has_email = 1 AND (email_open_rate >= 0.30 OR email_click_rate >= 0.05))
      OR (has_email = 0 AND pre_sessions_30d >= 3)
    )
),
segmented AS (
  SELECT
    customer_id,
    CASE                                    -- volgorde telt: Sales gaat voor
      WHEN orders_12m >= 1
       AND days_since_last_order <= 120
       AND customer_value_decile >= 6       THEN 'Sales'
      WHEN gift_affinity_score >= 0.6
       AND pre_sessions_30d >= 3
       AND (orders_12m <= 1 OR days_since_last_order > 120) THEN 'Inspiration'
    END AS segment
  FROM gated
)
SELECT
  customer_id,
  segment,
  -- Stabiele hash op customer_id: ongeveer 10% holdout, bij elke run dezelfde klanten.
  MOD(MOD(customer_id * 2654435761, 4294967296), 10) = 0 AS is_holdout
FROM segmented
WHERE segment IS NOT NULL;
