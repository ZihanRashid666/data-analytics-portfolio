# Delivery review in Power BI

**Question** — Where did orders arrive late, and which routes account for the largest share of delays?

[View the SQL analysis](../delivery/) or [download the complete project](https://github.com/ZihanRashid666/data-analytics-portfolio/archive/refs/heads/main.zip). Unzip it and open `bi/Delivery.pbip` in a current Power BI Desktop for Windows. Keep both sibling folders beside the file. Select **Refresh** to load the embedded table. No account, database credentials or local source paths are embedded in the model.

## A two-minute review

1. With the slicers cleared, check for **27,904 delivered orders**, **1,528 late** and a **5.48% late rate**.
2. Select **Top five by past delays**. Their share should be **55.0%** of all late orders, while the late rate within these five routes is **5.48%**. Those percentages have different denominators.
3. Clear the review filter and switch from July to August. The late rate rises from **1.34%** to **6.71%**. Check the mix of routes and the promised-date rules before interpreting this as an operational change.
4. Compare SP-SP with SP-RJ. SP-SP contributes the most late deliveries. Of SP-RJ's 159 delays, 109 reached seven days. These two routes call for different reviews.

## How the report works

The [model](Delivery.SemanticModel/model.bim) contains one monthly fact table, five DAX measures and a Power Query table of aggregate counts. The [build script](build.py) reproduces the project files with `python -m bi.build` at the repository root. It reads the monthly export and the historical rank table. Each visible route is in the top ten under at least one rule. All remaining routes are pooled into **Other lanes**. The pool is a total across routes, so do not rank it as a single route.

```dax
Late rate = DIVIDE ( [Late orders], [Delivered orders] )
Share of late orders =
DIVIDE (
    [Late orders],
    CALCULATE ( [Late orders], REMOVEFILTERS ( Shipments[Lane], Shipments[Review] ) )
)
```

The share keeps the selected month filter. The table is an illustrative historical snapshot with no connection to a production service. The project and report definitions were schema-checked and the embedded counts reconciled with SQL. Power BI Desktop rendering and DAX execution remain unverified.

Derived from [Olist on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See [data notes](../DATA.md).
