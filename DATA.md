# Data sources and scope

The Python loader reads six CSV files inside three public Kaggle archives. Only derived summaries are committed. Each source remains subject to its own terms. The studies are independent demonstrations and have no affiliation with the publishers.

| Study | Source and credit | Archive under `data/` | Input |
| --- | --- | --- | --- |
| Delivery | [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | `brazilian-ecommerce.zip` | Orders, items, sellers, customers |
| Rain | [Rain in Australia, Joe Young](https://www.kaggle.com/datasets/jsphyg/weather-dataset-rattle-package) | `weather-dataset-rattle-package.zip` | weatherAUS.csv |
| Retention | [Mobile Games A/B Testing, Aurelia Sui](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing) | `mobile-games-ab-testing.zip` | cookie_cats.csv |

### Delivery

Olist released the source under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The Olist-derived summaries, charts and embedded Power BI data here carry the same licence. Changes include aggregating item origins, filtering arrivals, comparing promised and actual dates and pooling smaller routes. No individual order, seller or buyer records are distributed.

### Brisbane

Australian Bureau of Meteorology observations, compiled by Graham Williams for Rattle and shared on Kaggle by Joe Young. The data card specifies Commonwealth of Australia copyright. The study uses only Brisbane rows and publishes model diagnostics. See the source card for use conditions. The forecast target is strictly more than 1 mm in the 24 hours ending at 9 am the next day.

### Retention

The Kaggle card credits [DataCamp](https://www.datacamp.com/projects/184) for the Cookie Cats experiment and lists the licence as unknown. This repository contains statistical findings and code only. Obtain the data directly from the source. Player IDs never leave the local analysis.

### Reproducibility

The six CSV checksums in [sources.py](sources.py) pin the input bytes. If Kaggle asks you to sign in or the download is unavailable, download the files from the links above and use the exact archive names in the table. The runner verifies both manual and automatic downloads. A checksum error means the source may have changed. Compare the schema, filters and results before accepting a new version.

The findings describe historical samples. These projects do not assert employer endorsement, realised savings or production deployment.
