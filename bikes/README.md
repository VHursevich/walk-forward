# Could we have seen October 29 coming?

[Explore the forecasts](https://vhursevich.github.io/walk-forward/). Select **Largest miss** and switch between a day and a week ahead. The daily count drops to 22. Even the day-ahead model predicts 5,743. The features cannot anticipate an abrupt interruption like this one.

### What changes with lead time?

The evaluation covers the same 366 dates in 2012 for every method. Each day ends with a complete rental count, assumed to be available immediately. Forecasts are rounded to the nearest rental.

| Model | Next-day WAPE | Seven-day WAPE |
| --- | ---: | ---: |
| Count seven days earlier | 19.83% | 19.83% |
| Mean of the last four matching weekdays | 16.80% | 16.80% |
| Ridge regression | 13.78% | 16.69% |

Weighted absolute percentage error is total absolute error divided by total actual rentals. The two weekday baselines are available at either horizon. The next-day regression gets to observe six additional days of counts.

A paired circular block bootstrap resamples runs of 14 adjacent days, with replacement, until there are 366 pairs. It repeats 2,000 times. Relative to the four-week mean, ridge changes WAPE by −3.01 percentage points for tomorrow (95% percentile interval −5.29 to −1.18) and −0.11 points for a week ahead (−1.41 to +1.38). The latter comparison is inconclusive. The script also tries 7- and 28-day blocks.

The intervals describe variation among these fixed error pairs. They do not cover refitting uncertainty or system changes outside this year. Circular blocks can place December next to January. The chart's orange band has a different purpose. It uses the 73rd smallest absolute error among the last 90 available errors for that horizon. It targets 80% coverage and achieves 77.60% and 74.86% respectively.

### Replay protocol

For a target date t and a lead h, train only on targets through t − h. Each historical feature vector is frozen at its own cutoff. The pending queue delays both training updates and interval errors until the label has arrived. The first 28 days provide lag history. The first prediction requires 90 labeled training rows. Forecasts from 2011 warm up the error window. The evaluation is a retrospective case study, with no separate untouched third year.

Each horizon gets its own linear regression with an unpenalized intercept and a fixed penalty of three on the remaining coefficients. Features include trend, two annual Fourier harmonics, weekdays, four weekly lags, latest count and recent 7- and 28-day averages. Count features use thousands of rentals. The model updates sufficient statistics and solves the normal equations by Cholesky decomposition. Actual weather, same-day rider categories and future counts never enter the inputs.

### Reproduce from the repository root

~~~sh
python3 -m bikes.replay
python3 -m bikes.uncertainty
python3 -m bikes.page > local.html
python3 -m unittest -v
~~~

Open local.html or download the CSV in the browser. The display is a static archive of forecasts. Changing the lead switches between independently fitted runs. The CSV covers the full year even when zoomed into one month.

### Source and license

Hadi Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The daily file and embedded actual counts are adapted from day.csv. Only the date and total rental count are retained. The columns are renamed and a constant series key is added. Forecasts and intervals are computed here.

To reconstruct the extract, download the [original UCI archive](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip) and run `python3 -m bikes.prepare path/to/archive.zip`. The extractor verifies the original day.csv digest, every date and the expected row count before writing bikes/daily.csv.
