-- Include only 2017 dates with a full set of ranked recordings in each chart.
WITH valid_chart AS (
    SELECT Date, Region FROM charts
    WHERE Region IN ('au','global') AND Date >= '2017-01-01' AND Date < '2018-01-01'
    GROUP BY Date, Region
    HAVING COUNT(*)=200 AND COUNT(DISTINCT Position)=200 AND COUNT(DISTINCT URL)=200
       AND MIN(Position)=1 AND MAX(Position)=200 AND MIN(Streams)>0
), shared AS (
    SELECT Date FROM valid_chart GROUP BY Date HAVING COUNT(*)=2
), entries AS (
    SELECT a.Date, a.Streams, a.Position, g.Position IS NULL AS outside
    FROM charts a JOIN shared d ON d.Date=a.Date
    LEFT JOIN charts g ON g.Date=a.Date AND g.URL=a.URL
                       AND g.Region='global' AND g.Position<=20
    WHERE a.Region='au' AND a.Position<=20
)
SELECT SUBSTR(Date,1,7) AS month, COUNT(DISTINCT Date) AS days,
       COUNT(*) AS entries, SUM(outside) AS outside_entries,
       SUM(Streams) AS streams, SUM(outside * Streams) AS outside_streams,
       100.0 * SUM(outside) / COUNT(*) AS entry_pct,
       100.0 * SUM(outside * Streams) / SUM(Streams) AS stream_pct
FROM entries GROUP BY SUBSTR(Date,1,7) ORDER BY month;
