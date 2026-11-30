-- Verschil in gemiddelde omzet per klant (28 dagen, niet-kopers tellen als 0),
-- met een 95%-betrouwbaarheidsinterval (normale benadering).
CREATE OR REPLACE VIEW Campaign.test_results AS
WITH stats AS (
  SELECT
    `group`               AS grp,
    COUNT(*)              AS n,
    AVG(revenue_28d)      AS gem,
    VAR_SAMP(revenue_28d) AS variantie
  FROM Campaign.campaign_results
  GROUP BY grp
),
paren AS (
  SELECT * FROM UNNEST([
    STRUCT('A' AS test, 'holdout' AS controle),
    STRUCT('B', 'holdout'),
    STRUCT('A', 'B')
  ])
),
verschillen AS (
  SELECT
    CONCAT(p.test, ' vs ', p.controle)            AS vergelijking,
    t.gem - c.gem                                 AS verschil,
    SQRT(t.variantie / t.n + c.variantie / c.n)   AS standaardfout
  FROM paren AS p
  JOIN stats AS t ON t.grp = p.test
  JOIN stats AS c ON c.grp = p.controle
)
SELECT
  vergelijking,
  ROUND(verschil, 2)                         AS verschil,
  ROUND(verschil - 1.96 * standaardfout, 2)  AS ondergrens,
  ROUND(verschil + 1.96 * standaardfout, 2)  AS bovengrens
FROM verschillen;
