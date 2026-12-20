# Should a field team prepare for rain at 9 am?

[Python notebook](../02_Brisbane_Rain.ipynb) · [Python script](analyse.py) · [Portfolio](../)

A planning alert can prompt a supervisor to check a forecast or prepare an indoor task. A false alarm uses time. A missed wet day can interrupt work. This study asks how costly a miss would need to be to justify more frequent alerts.

## Define the decision time

From 145,460 Australian observations, retain 3,193 Brisbane records. The target is more than 1 mm of rain in the 24 hours ending at 9 am the next day. All 3,157 labels that could be paired with the following calendar day's reading agreed with this definition. Exactly 1 mm counts as dry for this task.

Use month, earlier rainfall and 9 am weather readings. Exclude later observations, daily maxima and sunshine duration. After removing 32 unlabelled rows and a boundary observation, fit on 1,571 days before 2013, choose cutoffs on 697 days in 2013–14 and score 892 days in 2015–17. Median imputation, missingness indicators and scaling are fitted on the training data.

## Compare decisions on the same days

The baseline estimates historical rain frequency by month and whether the preceding 24 hours were wet, with smoothing towards the monthly rate. The challenger is logistic regression. For each, choose the validation cutoff that minimises false alarms plus four times the number of missed wet days. The four-unit penalty is an assumption.

| Rule | Cutoff | Wet days flagged | Misses | False alarms | Penalty |
| --- | ---: | ---: | ---: | ---: | ---: |
| Seasonal | 27% | 100 | 88 | 240 | 592 |
| Logistic regression | 23% | 133 | 55 | 198 | 418 |

The second rule lowers the simulated penalty by 29.4%. Its ROC AUC is 0.792 versus 0.619 for the baseline. It still produces 198 false alarms in 331 alerts, so a low-cost planning check is a better fit than automatically cancelling outdoor work.

## Test the assumption

At the four-unit penalty, the estimated improvement is 19.5 units per 100 days. A paired bootstrap with 5,000 resamples of 14-day calendar blocks gives a 95% interval of 11.1 to 28.0 units. The interval holds the fitted models and cutoffs fixed. Before use today, compare with recent forecasts and the team's actual disruption costs.

[Sample audit](results/audit.csv) · [Model scores](results/scores.csv) · [Calibration](results/calibration.csv) · [Cost scenarios](results/policies.csv) · [Uncertainty](results/comparison.csv)

Source data from [Rain in Australia on Kaggle](https://www.kaggle.com/datasets/jsphyg/weather-dataset-rattle-package). [Data notes](../DATA.md)
