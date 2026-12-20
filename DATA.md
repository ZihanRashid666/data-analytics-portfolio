# Kaggle data and metric definitions

Each notebook fetches a single public Kaggle ZIP. If Kaggle asks you to sign in, follow the source link and save the original ZIP with the listed filename inside `data/` next to the notebooks. Run the notebook again. Do not upload the original files to GitHub.

| Source | Archive name | CSV and snapshot size | Publisher’s Kaggle licence label |
| --- | --- | --- | --- |
| [Video Game Sales](https://www.kaggle.com/datasets/gregorut/videogamesales) by Gregory Smith, VGChartz | `videogamesales.zip` | vgsales.csv, 16,598 rows, version 2 | Unknown |
| [Movie Industry](https://www.kaggle.com/datasets/danielgrijalvas/movies) by Daniel Grijalva, IMDb | `movies.zip` | movies.csv, 7,668 rows, version 2 | CC0 |
| [Spotify’s Worldwide Daily Song Ranking](https://www.kaggle.com/datasets/edumucelli/spotifys-worldwide-daily-song-ranking) by Eduardo, Spotify Charts | `spotifys-worldwide-daily-song-ranking.zip` | data.csv, 3,441,197 rows, version 3 | Unknown |

The row counts above come from reading the downloaded files. The Movie Industry description refers to an earlier number of films. Each source retains its own terms. The repository publishes derived summaries, limited examples and analysis code. The archive checks in [audit.py](audit.py) hash the actual CSV bytes so a ZIP packaging change alone does not cause a mismatch.

## 01 · Game releases

- **Scope.** The catalogue contains 2,074 PS3 or Xbox 360 records dated 2007–2013. Release year describes when the game launched. Sales are the accumulated estimates in the source snapshot, expressed in millions of copies.
- **Matching.** Two PS3 rows share the title and year for *Madden NFL 13*. Removing both leaves 2,072 unique keys. The outer join identifies 675 pairs, 386 PS3-only rows and 336 Xbox-only rows. “Only” refers to this cleaned extract. The data cannot establish exclusivity.
- **Measures.** The signed gap is PS3 sales minus Xbox 360 sales. Count a win if one platform's figure is higher at the source precision. Ties include zero on both sides. Use the global field directly because regional estimates are rounded.
- **Outputs.** [Scope](results/games_scope.csv), [region](results/games_regions.csv), [regional crossover](results/games_crossover.csv), [genre and market](results/games_genres.csv). The crossover table has North America in rows and Europe in columns.

## 02 · Films

- **Scope.** Select 2010–2019 using the source year. Each year contributes 200 films. The 2,000 entries have distinct combinations of title, year and director. Use the main genre as supplied. The sample does not cover the entire industry.
- **Missing data.** Eight films lack gross and 481 lack a budget. Five are missing both. Use the 1,992 reported grosses for gross metrics and 1,516 complete pairs for multiples. Report the original dollars without inflation adjustment.
- **Measures.** The multiple is each film’s gross divided by its reported production budget. Take the median across eligible films. The three-times threshold is a reporting convention. Coverage is the count of complete pairs divided by the number of titles.
- **Outputs.** [All 16 genres](results/movies_genres.csv), [two five-year periods](results/movies_periods.csv), [budget floors](results/movies_floors.csv). The latter two keep the same eight genres selected at 50 complete pairs or more.

## 03 · Chart overlap

- **Scope.** Restrict to Australian and global Spotify charts in 2017. Keep only dates with 200 unique recordings, all positions from 1 to 200 and positive stream counts on each chart. The Australian file covers 362 days, the global chart covers 360 and 360 dates overlap.
- **Missing data.** Exclude 23 February, 6 March, 30–31 May and 2 June. Preserve three Australian Top 20 entries with blank track labels because their recording IDs are usable. Match IDs and dates exactly. An absent worldwide match has an unknown rank outside the published 200.
- **Measures.** The entry gap is the share of Australian Top 20 positions outside the same-day global Top 20. The stream gap weights these positions by their Australian streams. The shortlist table changes the worldwide cutoff while holding Australia at 20. Recalculate shares from summed counts after each filter.
- **Outputs.** [Monthly gaps](results/music_monthly.csv), [global shortlist coverage](results/music_shortlist.csv), [month and Australian position](results/music_bands.csv). The [Power BI project](bi/) uses only the last table.
