# Walk-forward validation

[Replay a year of Capital Bikeshare forecasts](https://vhursevich.github.io/walk-forward/). Inspect every cutoff, switch between one- and seven-day leads and download all 366 forecast pairs. The ridge model improves next-day WAPE by 3.01 percentage points against a four-week mean. A week ahead the gap shrinks to 0.11 points. [Protocol, uncertainty and UCI attribution](bikes/README.md).

## Try a smaller simulation

The weekly forecast wins overall in this simulated print studio. It loses on two of the three product lines.

~~~sh
python3 -m backtest sample/orders.csv results --gap 2
~~~

| Mean absolute error | Postcards | Posters | Zines | Combined WAPE |
| --- | ---: | ---: | ---: | ---: |
| Last value | 11.59 | 2.98 | 2.11 | 39.14% |
| Same day last week | 2.80 | 3.04 | 2.60 | 19.81% |
| Damped weekly change | 2.90 | 3.35 | 2.78 | 21.21% |
| Croston with SBA adjustment | 8.12 | 3.18 | 2.44 | 32.27% |

Postcards account for most of the volume. A single number hides both intermittent poster orders and the level shift in zines. To change the simulation, edit sample/printshop.py and redirect its output to a new CSV.

## What was known on the forecast date?

The first 28 days are training data. Two days pass before the first scored week, so the first target is three days after the training cutoff. Every model predicts through the gap. A weekly forecast advances its weekday even during those unscored days.

The default advances by seven days and retains the entire history. Use --rolling for a fixed training length. With --step 1 the same day appears at different leads. All metrics count each forecast decision separately. Short final horizons are dropped.

The results directory must be new. forecasts.csv contains all issued forecasts with cutoffs and target dates. metrics.csv groups by method, series and lead. Bias means forecast minus actual. WAPE divides the sum of absolute errors by the sum of actuals and stays blank when that denominator is zero.

### Error bands

At each cutoff, collect absolute errors from the same series, model and lead whose actuals have arrived. The radius is the order statistic at ceil((n + 1) × level), with --level 0.8 by default. Early folds with insufficient history have blank bands. Lower bounds stop at zero. Overlapping windows and temporal drift mean the requested coverage is a target, without a guarantee. For example, 309 of 399 seasonal forecasts have bands, and 84.1% of those cover the outcome.

### Bring a competing forecast

~~~sh
python3 -m backtest daily.csv comparison --external archived.csv --gap 2 --train 56 --horizon 7
~~~

* daily.csv needs series,day,actual. One row per calendar day per series, ISO dates, finite nonnegative numbers. Gaps are rejected so a missing observation cannot turn into zero demand.
* archived.csv needs series,cutoff,day,prediction. Require exactly one match per issued forecast. Extra, duplicate or absent keys abort the run. The file should contain the prediction **as issued** on the cutoff date. There is no way to detect a hindsight revision from the keys alone.

For custom estimators pass a dictionary of callables as methods to backtest.engine.simulate. Each receives only the training tuple, number of steps including the gap and season length. The lower-level windows.splits function returns half-open index ranges and works without dates.

Python 3.10+ and the standard library. Run `python3 -m unittest -v` for the examples and leakage checks.
