-- Two populations. A valid gross is enough for box office totals.
-- Ratios require both a valid gross and a positive production budget.
WITH scoped AS (
    SELECT genre, CASE WHEN gross > 0 THEN gross END AS amount,
           CASE WHEN gross > 0 AND budget > 0 THEN gross * 1.0 / budget END AS multiple
    FROM movies WHERE year BETWEEN 2010 AND 2019
), totals AS (
    SELECT genre, COUNT(*) AS titles, COUNT(amount) AS reported_gross,
           SUM(amount) AS total_gross, COUNT(multiple) AS complete,
           AVG(multiple) AS mean_x, SUM(CASE WHEN multiple >= 3 THEN 1 ELSE 0 END) AS count_3x
    FROM scoped GROUP BY genre
), ranked AS (
    SELECT genre, amount, multiple,
           ROW_NUMBER() OVER (PARTITION BY genre ORDER BY amount DESC) AS gr,
           ROW_NUMBER() OVER (PARTITION BY genre ORDER BY multiple DESC) AS xr
    FROM scoped
)
-- In descending order, nulls fall after all usable observations. For even
-- counts average the two central values. For odd counts they are identical.
SELECT genre, titles, reported_gross, total_gross,
       AVG(CASE WHEN gr IN ((reported_gross+1)/2, (reported_gross+2)/2)
           THEN amount END) AS median_gross,
       complete, AVG(CASE WHEN xr IN ((complete+1)/2, (complete+2)/2)
           THEN multiple END) AS median_x,
       mean_x, count_3x, 100.0 * complete / titles AS coverage_pct,
       100.0 * count_3x / NULLIF(complete,0) AS share_3x_pct
FROM ranked JOIN totals USING (genre)
GROUP BY genre, titles, reported_gross, total_gross, complete, mean_x, count_3x
ORDER BY genre;
