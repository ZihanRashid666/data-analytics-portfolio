-- Compare the same games. Exclude every instance of a duplicated key.
WITH scoped AS (
    SELECT Name, Year, Platform, Global_Sales, NA_Sales, EU_Sales, JP_Sales, Other_Sales,
           COUNT(*) OVER (PARTITION BY Name, Year, Platform) AS copies
    FROM games
    WHERE Platform IN ('PS3','X360') AND Year BETWEEN 2007 AND 2013
), pairs AS (
    SELECT p.Name, p.Year, p.Global_Sales AS ps, x.Global_Sales AS xb,
           p.NA_Sales AS ps_na, x.NA_Sales AS xb_na,
           p.EU_Sales AS ps_eu, x.EU_Sales AS xb_eu,
           p.JP_Sales AS ps_jp, x.JP_Sales AS xb_jp,
           p.Other_Sales AS ps_ot, x.Other_Sales AS xb_ot
    FROM scoped p JOIN scoped x ON p.Name = x.Name AND p.Year = x.Year
    WHERE p.Platform = 'PS3' AND x.Platform = 'X360' AND p.copies = 1 AND x.copies = 1
), regions AS (
    SELECT 'Global' AS Market, ps, xb FROM pairs
    UNION ALL SELECT 'North America', ps_na, xb_na FROM pairs
    UNION ALL SELECT 'Europe', ps_eu, xb_eu FROM pairs
    UNION ALL SELECT 'Japan', ps_jp, xb_jp FROM pairs
    UNION ALL SELECT 'Other regions', ps_ot, xb_ot FROM pairs
)
SELECT Market, ROUND(SUM(ps), 2) AS PS3_m, ROUND(SUM(xb), 2) AS Xbox_m,
       SUM(ps > xb) AS PS3_wins, SUM(xb > ps) AS Xbox_wins, SUM(ps = xb) AS Ties,
       ROUND(SUM(ps - xb), 2) AS Gap_m
FROM regions GROUP BY Market ORDER BY Market;
