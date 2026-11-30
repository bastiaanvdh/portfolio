-- Controle: komt de holdout in de view overeen met de holdout in de testresultaten?
-- Verwacht: 6689 klanten, 664 holdout, 0 afwijkingen.
SELECT
  COUNT(*)                                            AS klanten,
  COUNTIF(a.is_holdout)                               AS holdout,
  COUNTIF(a.is_holdout != (r.`group` = 'holdout'))    AS afwijkingen
FROM Campaign.audience AS a
JOIN Campaign.campaign_results AS r USING (customer_id);
