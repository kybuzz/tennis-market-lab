# Tennis market lab

Can a simple model beat the tennis betting market?  And if not, is there any other way to make a bet pay?  This repo tests both on 59,164 ATP and WTA matches from April 2010 to July 2025.

1. **The model loses.**  Elo forecasts are clearly worse than bookmaker closing odds, and tuning Elo closes only 7% of the gap.
2. **The model adds nothing.**  A forecast that combines Elo with the odds is no better than the odds alone.
3. **The price matters more than the forecast.**  Betting where Elo disagrees with the market lost 5.8%.  Betting only when some bookmaker's price beat Pinnacle's fair price returned +2.5% on paper.  [Reasons to doubt that number](#reasons-to-doubt-the-25) are below, and I would not bet on it as it stands.

![Return of each betting rule](results/returns.png)

## 1. Elo against the market

Elo rates each player overall and on each surface.  Lower log loss is better.

| Forecast | Accuracy | Log loss | Behind Pinnacle (95% interval) |
|---|---|---|---|
| Pinnacle closing odds | 67.9% | 0.589 | |
| Average closing odds | 68.0% | 0.589 | 0.0002 (0.0000 to 0.0005) |
| Elo, tuned | 65.6% | 0.616 | 0.027 (0.025 to 0.029) |
| Elo, standard settings | 65.5% | 0.619 | 0.029 (0.027 to 0.031) |

The tuned version answers the obvious objection that the first Elo was a weak opponent.  Its settings were chosen on 2005 to 2009 only, and those seasons are never scored.

![Forecasts against results](results/calibration.png)

Elo is also overconfident: players it gives about an 80% chance win 75% of the time.  Pinnacle's odds sit almost on the diagonal.

## 2. Does Elo know anything the market does not?

A worse forecast can still be useful if it carries different information.  To test that, I fitted a logistic regression on both forecasts and predicted each season from 2013 on, using only earlier seasons.

- Adding Elo improved log loss by 0.00008 (95% interval -0.00004 to 0.00019), which is not distinguishable from zero.
- Over the full sample the market gets a weight of 1.03 and Elo gets -0.07.  A useful second opinion would get a clearly positive weight.

## 3. Looking for a bet that pays

Every rule stakes one unit per bet.

| Rule | Price taken | Bets | Return | 95% interval | Winning seasons |
|---|---|---|---|---|---|
| Every favourite | Pinnacle | 58,912 | -2.6% | -3.2% to -2.1% | 0 of 16 |
| Every underdog | Pinnacle | 58,912 | -4.1% | -5.5% to -2.9% | 1 of 16 |
| Favourites at 1.25 or shorter | Pinnacle | 12,975 | -1.2% | -1.8% to -0.5% | 3 of 16 |
| Underdogs at 5.00 or longer | Pinnacle | 9,942 | -13.1% | -17.7% to -8.3% | 1 of 16 |
| Elo sees 5%+ value | Pinnacle | 40,302 | -5.8% | -7.2% to -4.5% | 1 of 16 |
| Elo sees 20%+ value | Pinnacle | 19,262 | -8.3% | -10.8% to -6.1% | 1 of 16 |
| Bet365 beats Pinnacle's fair price | Bet365 | 6,941 | +0.6% | -2.1% to +3.2% | 9 of 16 |
| Best price beats Pinnacle's fair price | Best listed | 50,731 | +2.5% | +1.6% to +3.3% | 14 of 16 |
| Same, ignoring prices 10%+ above Pinnacle | Best listed | 43,741 | +1.6% | +0.8% to +2.4% | 12 of 16 |

The more value Elo claims to see, the more it loses.  A large disagreement with the market is usually Elo's mistake.

The last three rows use no model.  They take Pinnacle's odds, remove its margin to get a fair price, and bet when another bookmaker pays more than that.

### Reasons to doubt the +2.5%

- **Nobody could have placed all these bets.**  The best price is the highest one recorded at any bookmaker.  The data does not say which bookmaker, when, or for how much money.
- **It rests on small margins.**  Getting prices 2.4% worse than the recorded best would wipe out the profit.  Leaving out prices 10% or more above Pinnacle, which are the likeliest to be stale or mistyped, already cuts the return to 1.6%.
- **It fades at the one named bookmaker.**  The same rule at Bet365 alone is not distinguishable from zero.
- **Bookmakers often limit customers who win this way.**  That cost is not in the data.

The next real test is forward: record live prices with timestamps, and count only bets that were still available when the rule fired.

## How it guards against fooling itself

- **No look-ahead.**  Ratings are read before the match that updates them, and a test checks that adding later matches leaves earlier forecasts unchanged.
- **Separate tuning data.**  Settings come from seasons that are never scored.
- **Honest intervals.**  Matches at one tournament are related, so the bootstrap resamples whole tournaments instead of single matches.
- **Retirements stay in.**  Dropping them would use something nobody knows before the match.  Leaving them out moves the favourites' return from -2.6% to -2.1%.  Here the player who advances wins the bet, although real bookmaker rules vary.
- **Clean names.**  The sources spell 64 players more than one way (Del Potro J.M. and Del Potro J. M.), which would split their ratings.  Walkovers do not move ratings.

## Run it

```bash
pip install -r requirements.txt
sh get_data.sh
python analysis.py data      # about 10 seconds
python -m pytest tests
```

`get_data.sh` fetches fixed versions of the data, so the numbers above should reproduce exactly.  The full tables are in [`results/`](results).

| File | What it does |
|---|---|
| `tennis_lab/data.py` | Loads and cleans the two sources |
| `tennis_lab/elo.py` | Ratings, forecasts and tuning |
| `tennis_lab/odds.py` | Removes the bookmaker's margin (proportional, power and Shin methods) |
| `tennis_lab/stats.py` | Bootstrap intervals and the combined forecast |
| `analysis.py` | Runs every test and writes `results/` |

## Limits

- Elo sees only match results.  It knows nothing about injuries, fatigue or news, which the odds do reflect.
- Closing odds are the hardest prices to beat.  This says nothing about earlier or in-play prices.
- These are simulated bets for research, not betting advice.

## Data

The match results and odds come from two public repositories, [0xsimulacra/MLT](https://github.com/0xsimulacra/MLT) and [mpenn114/rss-wimbledon-2025](https://github.com/mpenn114/rss-wimbledon-2025).  The second takes its data from [tennis-data.co.uk](http://www.tennis-data.co.uk/alldata.php).  No match data is stored in this repo.

## Related

[What I learned running a team of AI agents](docs/running-a-team-of-ai-agents.md) describes the wider research project this analysis came out of.  The agent system itself is not in this repo.

I built this with help from AI coding tools.
