# Tennis market lab

How good is a simple tennis model compared with the betting market?  This repo rates players with Elo, compares the forecasts with bookmaker closing odds on 57,068 ATP and WTA matches (April 2010 to July 2025), and simulates flat one-unit bets to see whether the model finds any value.

**Short answer: no.**  The market forecasts better than Elo, and betting where Elo disagrees with the market loses money.  The more Elo disagrees, the bigger the loss.

![Forecasts against results](calibration.png)

## Results

**Forecast quality.**  Lower is better for log loss and Brier score.

| Forecast | Accuracy | Log loss | Brier |
|---|---|---|---|
| Pinnacle closing odds | 68.3% | 0.585 | 0.201 |
| Average closing odds | 68.3% | 0.585 | 0.201 |
| Elo | 65.9% | 0.613 | 0.213 |

**Simulated bets** at Pinnacle closing odds, one unit each.

| Rule | Bets | Return per unit | 95% interval |
|---|---|---|---|
| Every favourite | 56,825 | -2.1% | -2.7% to -1.6% |
| Every underdog | 56,825 | -5.7% | -7.0% to -4.4% |
| Elo sees 5%+ value | 38,974 | -5.9% | -7.3% to -4.5% |
| Elo sees 20%+ value | 18,538 | -8.5% | -10.8% to -6.1% |
| Favourites at 1.25 or shorter | 12,576 | -0.5% | -1.2% to 0.2% |
| Underdogs at 5.00 or longer | 9,644 | -17.2% | -22.2% to -12.1% |

The last two rows show the favourite-longshot bias: long shots are priced much worse than heavy favourites.  It tells you what to avoid.  It is not a way to win, because even the shortest favourites do not show a profit.

## Run it

```bash
pip install -r requirements.txt
sh get_data.sh
python analysis.py data
python -m pytest tests
```

## How it works

- **Elo.**  Each player has an overall rating and one per surface, and the forecast averages the two.  Each rating is read before the match updates it, so results never leak into forecasts.  Earlier seasons only warm up the ratings.
- **Margin removal.**  Odds are turned into fair probabilities with the power method.  Proportional and Shin methods are also included, and all three score almost the same here.
- **Filters.**  Only completed matches count, both players need at least 20 earlier matches, and prices that look like typos are dropped.

## Limits

- Elo sees only match results.  It knows nothing about injuries, fatigue or news, which the odds do reflect.
- Bets use closing odds, and matches ended by retirement are left out.
- These are simulated bets for research, not betting advice.

## Data

The match results and odds come from two public repositories, [0xsimulacra/MLT](https://github.com/0xsimulacra/MLT) and [mpenn114/rss-wimbledon-2025](https://github.com/mpenn114/rss-wimbledon-2025).  The second takes its data from [tennis-data.co.uk](http://www.tennis-data.co.uk/alldata.php).  No data is stored in this repo.

I built this with help from AI coding tools.
