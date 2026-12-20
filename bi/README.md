# Spotify Australia in Power BI

[Open the Python analysis](../03_Spotify_Australia.ipynb) · [View the 48 aggregate rows](../results/music_bands.csv) · [Read the DAX measures](SpotifyAU.SemanticModel/model.bim)

This optional report compares Australian Top 20 entries with the global Top 20 on 360 dates in 2017. Download the [project ZIP](https://github.com/ZihanRashid666/data-analytics-portfolio/archive/refs/heads/main.zip), extract it, then open `bi/SpotifyAU.pbip` in Power BI Desktop for Windows. Keep both sibling directories with it. Select **Refresh** to load the embedded aggregate data.

## Three checks for the reader

| Filter | Chart entries | Outside global Top 20 | Entry gap | Stream gap |
| --- | ---: | ---: | ---: | ---: |
| All | 7,200 | 2,078 | 28.86% | 24.03% |
| February only | 540 | 221 | 40.93% | 35.04% |
| Australian positions 16–20 only | 1,800 | 1,107 | 61.50% | 60.82% |

Clear both slicers before each example. The position slicer refers to the Australian ranking. An entry is one recording on one date. Streams count only the plays reported for that recording on the Australian chart on that date.

## Rebuild

Run the music notebook, then `python -m bi.build` from the repository root. The Python script generates a local project with nine visuals, two slicers among them, and six measures. The two gap measures divide sums so a February entry receives the same weight as a January entry.

```dax
Entry gap = DIVIDE ( [Outside entries], [Chart entries] )
Stream gap = DIVIDE ( [Outside streams], [AU streams] )
```

The project definitions were checked against Microsoft’s schemas. The embedded records reconcile to the notebook and the monthly SQL totals. Rendering and DAX execution in Power BI Desktop remain unverified.
