# Where should a delivery team investigate first?

[Python notebook](../01_Delivery_Analytics.ipynb) · [SQL](lanes.sql) · [Power BI](../bi/) · [Portfolio](../)

A manager can review five routes. The goal is to cover as many late orders as possible within that limit. A route here means the seller's state paired with the customer's state. It approximates the journey because the source has no physical route logs.

## Count an order once

The four Olist tables include 99,441 orders and 112,650 item records. Joining first and then counting rows would give multi-item orders extra weight. The notebook groups the item records by order, checks the seller states and validates the joins. The SQL query independently implements the same logic.

The [exclusion audit](results/audit.csv) removes 2,963 orders without delivered status, 8 with missing dates, 509 with multiple origin states and 324 outside the study period. Late means arriving on a calendar date after the promised date.

## Rank before comparing outcomes

Use the 67,733 arrivals from January 2017 through April 2018 to rank the 58 routes with at least 100 orders each. Freeze the rankings, then evaluate them on all 27,904 eligible arrivals between May and August 2018. The denominator for coverage includes every late delivery, even on routes with little or no history.

| Five routes ranked by | Orders on selected routes | Late orders covered | Share of all delays | Late rate on selected routes |
| --- | ---: | ---: | ---: | ---: |
| Past number of delays | 15,336 | 841 | 55.04% | 5.48% |
| Past order volume | 15,475 | 780 | 51.05% | 5.04% |
| Past delay rate | 2,483 | 207 | 13.55% | 8.34% |

Changing the fifth route from São Paulo–Paraná to São Paulo–Bahia accounts for the 61 extra late orders covered by the first rule. At one slot, the busiest route covers 487 delayed orders versus 159 for the historical delay leader. At three slots the two lists match.

## What to do next

Start with SP–RJ, SP–SP, SP–MG, SP–BA and SP–RS. Look at the promised dates, carrier handoffs and dispatch times on each. Test whether an intervention actually changes delivery performance. The count of delays covered by an investigation cannot tell us how many could have been prevented.

[Historical rankings](results/history.csv) · [Alternative budgets](results/policy.csv) · [Monthly totals](results/monthly.csv)

Adapted from [Olist on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [Data notes](../DATA.md)
