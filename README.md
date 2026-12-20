# Zihan Rashid | Entertainment data analytics

**Python · pandas · SQL · Power BI**

Three decisions for a games publisher, a film buyer and an Australian music editor. Each Jupyter notebook starts with a question, checks the source records and turns the findings into a recommendation.

| Open a Python notebook | What to look for | Change one input |
| --- | --- | --- |
| [01 · PS3 vs Xbox 360](01_Console_Sales.ipynb) | Matching the same releases reverses the sales lead | Set `genre` to `"Shooter"` |
| [02 · Movie box office](02_Movie_Box_Office.ipynb) | Three measures give three different genre leaders | Set `budget_floor_m` to `10` |
| [03 · Spotify Australia](03_Spotify_Australia.ipynb) | The global Top 20 misses almost a quarter of local Top 20 streams | Change `global_depth` to `100` |

[Download the portfolio ZIP](https://github.com/ZihanRashid666/data-analytics-portfolio/archive/refs/heads/main.zip) · [Kaggle sources](DATA.md) · [10 CSV reports](results/) · [SQL checks](sql/) · [Power BI files](bi/)

## 01 · Which console sold more copies of the same games?

Xbox 360 leads by 2.60 million copies across the listed PS3 and Xbox 360 releases from 2007 to 2013. Match each game on title and release year and the lead switches to PS3 by 9.90 million. The difference comes from which games enter the comparison.

![The Xbox 360 lead of 2.60 million across all rows becomes a PS3 lead of 9.90 million across 675 matched releases](assets/games.svg)

**A publisher should split the comparison by territory.** For 298 of the 675 matches, Xbox 360 leads in North America while PS3 leads in Europe. Just 11 matches go the other way. *Grand Theft Auto V* is one of the 298. The notebook also shows how the source’s unusual label for *FIFA Soccer 13* changes two genre totals.

[Python notebook](01_Console_Sales.ipynb) · [SQL join](sql/games.sql) · [Regional totals](results/games_regions.csv) · [Genre detail](results/games_genres.csv)

## 02 · What does a box office ranking reward?

For 2,000 films from 2010 to 2019, the answer depends on whether a buyer wants total box office, the typical gross per film or gross relative to production budget. The comparison below includes genres with at least 50 films with both financial fields.

![Action leads on total gross, animation on median gross and horror on median gross-to-budget multiple](assets/movies.svg)

**A buyer should check budget coverage before comparing genres.** Only 1,516 films have both measures. In horror, raising the minimum budget to 5 million lowers the median multiple from 7.39× to 5.49×. Marketing expenses, distribution fees and cinema revenue splits are unavailable, so the multiple cannot establish profitability.

[Python notebook](02_Movie_Box_Office.ipynb) · [SQL medians](sql/movies.sql) · [Genre scorecard](results/movies_genres.csv) · [Budget filters](results/movies_floors.csv)

## 03 · What does a global music shortlist miss in Australia?

The global Top 20 omitted 2,078 of 7,200 Australian Top 20 chart entries on the same dates. Those entries accounted for 234.88 million streams in the 2017 sample. One song can appear on many dates.

![Australian entries outside the global Top 20 range from 3% at positions 1–5 to 61.5% at positions 16–20](assets/music.svg)

**An editor could start with the global Top 50, then check the Australian chart.** Expanding the shortlist from 20 to 50 raises historical coverage of Australian Top 20 streams from 75.97% to 94.06%. Most of the remaining editorial work should focus on the lower local positions. This measures which recordings appear on each list. It cannot estimate the effect of playlist placement.

[Python notebook](03_Spotify_Australia.ipynb) · [SQL reconciliation](sql/music.sql) · [Monthly report](results/music_monthly.csv) · [Power BI walkthrough](bi/)

## Run the notebooks with Anaconda

1. Extract the [ZIP](https://github.com/ZihanRashid666/data-analytics-portfolio/archive/refs/heads/main.zip) to a writable folder.
2. Launch **JupyterLab** or **Jupyter Notebook** in Anaconda Navigator. Open any of the three `.ipynb` files with a Python 3 kernel.
3. Select **Run → Run All Cells**. The first run retrieves the study’s Kaggle ZIP under `data/` and saves summaries under `results/`. See [manual downloads](DATA.md) if Kaggle requests sign-in.
4. Find **Try it**, edit the indicated value and run the remaining cells again. The written findings describe the default settings.

Each notebook works on its own with pandas, NumPy and Matplotlib. The charts and tables are saved for viewing without a local installation. To create a clean environment, run the following in Anaconda Prompt from the project directory.

```bash
conda env create -f environment.yml
conda activate entertainment-analytics
jupyter lab
```

### Reconcile the reports

Run all three notebooks first. The following commands compare the main tables with independent SQLite queries, regenerate the figures and the Power BI project, and run automated checks.

```bash
python audit.py
python charts.py
python -m bi.build
python -m unittest discover -s tests -v
```

For a single study, use `python audit.py games`, `python audit.py movies` or `python audit.py music`. The checks compare the underlying CSV files with recorded checksums. Tests that use the raw archives skip when they are absent.

These are AI-assisted portfolio projects based on historical Kaggle snapshots. All calculations are available for review. The commercial scenarios are illustrative and the original data files stay local.
