# Zihan Rashid | Python data analytics

Three business questions, each explored in a standalone Jupyter notebook. Open any notebook to see the Python code, charts and results directly on GitHub.

| Open a notebook | Decision | Try changing |
| --- | --- | --- |
| [01 · Delivery delays](01_Delivery_Analytics.ipynb) | Which five routes should an operations team review first? | `route_budget` |
| [02 · Brisbane rain](02_Brisbane_Rain.ipynb) | When should a field team start preparing for wet weather? | `miss_cost` |
| [03 · Player retention](03_Retention_AB_Test.ipynb) | Should a game move its first progress gate from level 30 to 40? | `planned_share` |

**[Download the projects as a ZIP](https://github.com/ZihanRashid666/data-analytics-portfolio/archive/refs/heads/main.zip)** · [Kaggle sources and licences](DATA.md) · [Automated checks](tests/)

## 01 · Delivery operations

**A team with five review slots should start with routes that had the most delays.** Those routes accounted for 841 of 1,528 late deliveries in the next four months. Choosing the five busiest routes covered 780. With only one slot, the busiest route wins. The choice depends on the team's capacity.

![Coverage of future delays under three route ranking rules](assets/delivery.svg)

[Open the pandas notebook](01_Delivery_Analytics.ipynb) · [See how orders were counted](delivery/) · [Compare the SQLite query](delivery/lanes.sql) · [Explore the Power BI project](bi/)

## 02 · Brisbane field planning

**Use the alert to trigger a low-cost check before committing staff.** At the selected threshold, the model missed 55 wet days and raised 198 false alarms across 892 test days. The seasonal rule missed 88 and raised 240. Even with that improvement, just 40% of the model's alerts were correct.

![Improvement in weighted errors for four assumed costs of missing rain](assets/brisbane.svg)

[Open the scikit-learn notebook](02_Brisbane_Rain.ipynb) · [Read the evaluation design](brisbane/) · [Compare the thresholds](brisbane/results/policies.csv)

## 03 · Product experimentation

**Keep the first gate at level 30 while checking assignment logs.** Of 90,189 players, 19.02% in the level-30 group and 18.20% in the level-40 group returned on day seven. The difference is more convincing than the day-one result. The planned allocation is missing from the dataset.

![Differences in return rates on day one and day seven with confidence intervals](assets/retention.svg)

[Open the SciPy notebook](03_Retention_AB_Test.ipynb) · [Read the experiment audit](retention/) · [Inspect the estimates](retention/results/effects.csv)

## Run in Anaconda

1. Download the ZIP and extract it to a writable folder.
2. In **Anaconda Navigator**, launch **JupyterLab** or **Jupyter Notebook**. Open one of the three `.ipynb` files with a Python 3 kernel.
3. Choose **Run → Run All Cells**. The first run downloads that study's archive from Kaggle into `data/`. If the download requires sign-in, follow the [manual download instructions](DATA.md).
4. Find the **Try it** prompt, edit the suggested value and run the cells again. The saved conclusions describe the original settings.

Each notebook runs independently. An environment file is included for a clean setup in Anaconda Prompt.

```bash
conda env create -f environment.yml
conda activate zihan-analytics
jupyter lab
```

## Reproduce the exports and checks

The supplementary Python scripts create the CSV summaries, GitHub figures and Power BI project. Run these commands from the extracted project folder. The first command is only needed in a Python environment without the listed packages.

```bash
python -m pip install -r requirements.txt
python run.py --download
python charts.py
python -m bi.build
python -m unittest discover -s tests -v
```

Use `python run.py brisbane --download` to rebuild a single study. Other choices are `delivery` and `retention`. The tests use the committed outputs and run three additional source checks when the Kaggle archives are available. The delivery runner uses SQLite, providing an independent check on the pandas notebook.

These are AI-assisted portfolio studies using historical public data. All reported outcomes come from the supplied analysis. The operational scenarios are illustrative. See [source credits and usage conditions](DATA.md), including the [Olist licence](https://creativecommons.org/licenses/by-nc-sa/4.0/) for the derived delivery chart and summaries.
