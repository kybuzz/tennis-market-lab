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

## 4. Would a team of AI agents reach the same answers?

The three results above came from tests I chose.  [`agents/`](agents) hands the same question to a small team of AI agents and lets them choose the tests.  They broadly agreed, with one gap.

| Result above | What the agents found in 4 runs |
|---|---|
| 1. Elo loses to the market | All 4 runs.  No Elo setting they tried came close. |
| 2. Elo adds nothing to the market | All 4 runs.  Every blend's interval included zero. |
| 3. Betting on Elo's disagreements loses | All 4 runs.  No bet chosen by Elo passed. |
| 3. The best price beats Pinnacle's fair price, on paper only | 1 run of 4.  The other three never tried that rule. |

The team has four roles.  The coordinator, researcher and judge ran on Gemini, and the challenger ran on a different AI service (an open model hosted by Groq).

- A **coordinator** sets each round's brief and writes the conclusions at the end.
- A **researcher** proposes ideas, each with its reason written down before it is tested.
- A **judge** that did no research screens proposals and rules on whatever passes.
- A **challenger** tries to break every result that passes.
- A **scorer**, which is ordinary code in [`agents/lab.py`](agents/lab.py), does all the arithmetic.  No agent can run code or change a test.

The agents only see results from 2010 to 2018.  Seasons from 2019 on are held out and scored once per idea, after proposing has ended.  An idea passes only if its whole 95% interval is above zero on at least 300 bets, and every idea tested is counted.

Three runs of four rounds tested 18 ideas each, and nothing passed.  One run of eight rounds tested 38 ideas.  In round two its researcher proposed backing underdogs at the best listed price whenever that beats Pinnacle's fair price.  That returned +4.0% (1.2% to 6.8%) on the seasons it could see and +5.8% (2.2% to 9.3%) on the held-out seasons.  The challenger then attacked it:

| Attack | Held-out return | Survived |
|---|---|---|
| Take Bet365's price instead of the best one | +3.3% (-3.8% to +10.3%) | no |
| Assume every price was 5% worse than recorded | +0.5% (-2.9% to +3.8%) | no |
| Skip prices more than 1.1 times Pinnacle's | +4.8% (+1.0% to +8.3%) | yes |
| Drop matches that ended in a retirement | +4.9% (+1.2% to +8.6%) | yes |

The judge ruled it "paper only".  Four variants of the same rule got the same verdict, and nothing was ruled to hold.  The full record of every run, including what each agent was sent and what it replied, is in [`results/agents/`](results/agents).

What this does and does not show:

- **The agents did not find anything I had missed**, and with four rounds they missed the one result worth arguing about.  How much a run finds depends on how long it runs and on chance.
- **The rules did the work.**  Once the best-price rule passed, the researcher proposed 18 more variants of it by tour, surface, odds range and size of the gap.  Thirteen ideas passed on the seasons it could see, where about one would by luck.  Only five passed again on the held-out seasons, and none survived the challenger.
- **The first version of the checks had a hole.**  In the eight-round run the challenger first wrote three of every four attacks in a form the scorer refused, and the judge passed three ideas as "holds" on the one attack that ran.  Attacks are now sent back once to be restated, and an idea cannot hold unless it survives every attack that ran.  The research rounds of that run were kept and only the later steps were repeated.
- **This is a new, small rebuild.**  It is not the private system described in [the write-up](docs/running-a-team-of-ai-agents.md), which was larger and ran for weeks.  It follows that system's second design.

## Run it

```bash
pip install -r requirements.txt
sh get_data.sh
python analysis.py data      # about 10 seconds
python -m pytest tests
```

`get_data.sh` fetches fixed versions of the data, so the numbers above should reproduce exactly.  The full tables are in [`results/`](results).

The agents need keys for the AI services they use.  Any service with an OpenAI-style chat API works, and each role can use a different one.  A run of four rounds makes about 15 requests and takes about three minutes.  Its results will differ from run to run.

```bash
export GEMINI_API_KEY=... GROQ_API_KEY=...
python -m agents.run data --challenger groq:openai/gpt-oss-120b --out results/agents/mine
```

| File | What it does |
|---|---|
| `tennis_lab/data.py` | Loads and cleans the two sources |
| `tennis_lab/elo.py` | Ratings, forecasts and tuning |
| `tennis_lab/odds.py` | Removes the bookmaker's margin (proportional, power and Shin methods) |
| `tennis_lab/stats.py` | Bootstrap intervals and the combined forecast |
| `analysis.py` | Runs every test and writes `results/` |
| `agents/lab.py` | The scorer: the tests agents can ask for, the held-out seasons and the pass mark |
| `agents/roles.py` | What each agent is told |
| `agents/run.py` | Runs the rounds, the held-out test, the attacks and the verdicts, then writes the report |
| `agents/llm.py` | Sends requests to an AI service and records every exchange |

## Limits

- Elo sees only match results.  It knows nothing about injuries, fatigue or news, which the odds do reflect.
- Closing odds are the hardest prices to beat.  This says nothing about earlier or in-play prices.
- These are simulated bets for research, not betting advice.

## Data

The match results and odds come from two public repositories, [0xsimulacra/MLT](https://github.com/0xsimulacra/MLT) and [mpenn114/rss-wimbledon-2025](https://github.com/mpenn114/rss-wimbledon-2025).  The second takes its data from [tennis-data.co.uk](http://www.tennis-data.co.uk/alldata.php).  No match data is stored in this repo.

## Related

[What I learned running a team of AI agents](docs/running-a-team-of-ai-agents.md) describes the wider research project this analysis came out of.  That private system is not in this repo.  Section 4 above is a small public rebuild of its design.

I built this with help from AI coding tools.
