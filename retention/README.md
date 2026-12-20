# Should the first game gate move to level 40?

[Python notebook](../03_Retention_AB_Test.ipynb) · [Python script](analyse.py) · [Portfolio](../)

A game gate pauses progress until a player waits or takes another action. The product question is whether moving the first gate ten levels later keeps more players coming back. The data cover 90,189 unique players. Keep the 3,994 who played zero rounds because the number of rounds was measured after assignment.

## Read the outcome

| Return metric | Level 30 | Level 40 | Level 40 minus 30 | 95% interval, percentage points |
| --- | ---: | ---: | ---: | ---: |
| Day seven | 19.02% | 18.20% | −0.82 pp | −1.33 to −0.31 |
| Day one | 44.82% | 44.23% | −0.59 pp | −1.24 to +0.06 |

The day-seven gap corresponds to about 82 fewer returning players per 10,000 assigned to level 40. The day-one interval includes zero. The notebook uses Newcombe intervals based on Wilson scores. The same conclusions hold with 97.5% intervals for a Bonferroni check across the two outcomes.

## Check two different risks

1. **Assignment.** There are 44,700 players at level 30 and 45,489 at level 40. If the plan specified 50% for level 40, an exact binomial test gives p = 0.0087. If the plan specified 50.5%, p = 0.7092. The file contains no target allocation, so check the experiment configuration before diagnosing a tracking problem.
2. **Missing players.** A deliberately extreme exercise asks how many additional level-40 players would reverse the sign if every one returned on day seven. The answer is 461. This describes a hypothetical sensitivity bound. It provides no evidence that players were lost.

Keep the first gate at level 30 for now. Verify assignment logs, exclusions and equal follow-up time. If those checks fail, repeat the test with a documented allocation and primary outcome.

[Group counts](results/groups.csv) · [Intervals](results/effects.csv) · [Allocation checks](results/allocation.csv) · [Missing-data scenarios](results/sensitivity.csv)

Source data from [Mobile Games A/B Testing on Kaggle](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing). [Data notes](../DATA.md)
