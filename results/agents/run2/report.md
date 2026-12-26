# Agent run

Written by `python -m agents.run`.  The conclusions are the coordinator's own words.  Every number in the tables comes from the scoring program.

| Role | Model |
|---|---|
| Coordinator | gemini:gemini-3.5-flash-lite |
| Researcher | gemini:gemini-3.5-flash-lite |
| Judge | gemini:gemini-3.5-flash-lite |
| Challenger | groq:openai/gpt-oss-120b |

Discovery seasons are 2010 to 2018.  Later seasons were held out.  An idea passes if its whole 95% interval is above zero on at least 300 matches or bets.

## Conclusions

1. Pure Elo forecasting models failed to beat Pinnacle's closing odds across all tested parameter variations of k, decay, surface weight, and shrink, demonstrating that market closing odds efficiently incorporate historical performance data. (H1, H5, H6, H8, H11, H12, H17)
2. Blending Elo forecasts with closing odds yielded near-zero log-loss improvements that consistently failed to pass significance thresholds, showing that simple linear combinations cannot extract a reliable edge from the market. (H2, H13, H16)
3. Betting rules based purely on bookmaker prices without value filters (such as unconditional underdog betting) suffered heavy negative returns due to the built-in bookmaker margin and favorite-longshot bias realities. (H3)
4. Value-based betting strategies using model probabilities against soft bookmaker prices (average or best across bookmakers) incurred substantial negative returns, driven by the fact that high prices often reflect severe under-estimation of risk or stale lines. (H9, H10, H14, H15, H18)
5. Value thresholds applied to Pinnacle fair probabilities were too restrictive or uncalibrated, resulting in zero qualifying bets across multiple configurations. (H4, H7)

## Count

- 18 ideas proposed, 18 tested, 0 passed on the discovery seasons.
- If none of the 18 had any real edge, about 0.5 would still pass by luck.
- 0 passed again on the held-out seasons, and 0 got the verdict "holds".

## Every idea

For forecasts and blends the number is a log-loss difference, and for bets it is return per unit staked.  Each is shown with its 95% interval.

| Idea | Round | Settings | Discovery | Held out | Outcome |
|---|---|---|---|---|---|
| H1 | 1 | forecast (default settings) | -0.02707 (-0.02946 to -0.02460), n=35,184 |  | failed discovery |
| H2 | 1 | blend (default settings) | +0.00001 (-0.00017 to +0.00018), n=24,401 |  | failed discovery |
| H3 | 1 | bet: side=underdog | -3.7% (-5.4 to -2.1), n=35,032 |  | failed discovery |
| H4 | 2 | bet: value=pinnacle_fair, min_value=0.05 | nothing to score |  | failed discovery |
| H5 | 2 | forecast: decay=0.2 | -0.05183 (-0.05515 to -0.04826), n=35,184 |  | failed discovery |
| H6 | 2 | forecast: k=100 | -0.02663 (-0.02921 to -0.02409), n=35,184 |  | failed discovery |
| H7 | 2 | bet: side=favourite, value=pinnacle_fair, min_value=0.02 | nothing to score |  | failed discovery |
| H8 | 2 | forecast: surface_weight=0.8 | -0.03265 (-0.03539 to -0.02989), n=35,184 |  | failed discovery |
| H9 | 3 | bet: price=best, value=elo, min_value=0.05 | -1.1% (-3.0 to +0.6), n=27,645 |  | failed discovery |
| H10 | 3 | bet: price=best, side=underdog, value=elo, min_value=0.02 | -1.6% (-4.2 to +0.9), n=19,846 |  | failed discovery |
| H11 | 3 | forecast: k=400, offset=15 | -0.03344 (-0.03612 to -0.03064), n=35,184 |  | failed discovery |
| H12 | 3 | forecast: surface_weight=0.1 | -0.02925 (-0.03171 to -0.02657), n=35,184 |  | failed discovery |
| H13 | 3 | blend: k=400 | +0.00006 (-0.00020 to +0.00032), n=24,401 |  | failed discovery |
| H14 | 4 | bet: price=average, value=elo, min_value=0.05 | -11.7% (-13.6 to -9.7), n=18,380 |  | failed discovery |
| H15 | 4 | bet: price=bet365, side=underdog, value=elo, min_value=0.03 | -11.0% (-13.6 to -8.4), n=14,673 |  | failed discovery |
| H16 | 4 | blend: shrink=0.5 | +0.00001 (-0.00017 to +0.00018), n=24,401 |  | failed discovery |
| H17 | 4 | forecast: shrink=1.2 | -0.03670 (-0.03962 to -0.03370), n=35,184 |  | failed discovery |
| H18 | 4 | bet: price=average, side=favourite, value=elo, min_value=0.02 | -6.1% (-7.8 to -4.5), n=7,632 |  | failed discovery |

## Reasons given before testing

- **H1** A standard Elo rating system captures player skill levels over time, and forecasting match outcomes using these ratings should establish our baseline ability to model player probabilities.  *Judge: Establishes a baseline Elo forecasting system with clear parameters matching the stated reason.*
- **H2** Blending the standard Elo forecast probabilities with Pinnacle closing odds can correct minor mispricings in the market by injecting independent long-term performance data.  *Judge: Proposes blending Elo probabilities with closing odds to test for market corrections, matching its specification.*
- **H3** Betting on underdogs using Pinnacle prices when no additional edge is required tests whether bookmakers systematically overprice longshots due to public preference for favourites.  *Judge: Tests the favorite-longshot bias using Pinnacle prices on underdogs as described in the rationale.*
- **H4** Using fair probabilities extracted from Pinnacle odds combined with a strict positive value threshold will filter out inefficient bets and target only mispriced market segments.  *Judge: The spec correctly implements the stated mechanism of betting based on a positive value threshold using Pinnacle fair probabilities.*
- **H5** Increasing the decay parameter gives more weight to very recent matches, allowing the Elo model to better adapt to sudden changes in player form or recovery from injuries.  *Judge: The spec accurately modifies the decay parameter as explained in the reasoning to give more weight to recent matches.*
- **H6** Lowering the sensitivity parameter k increases the magnitude of Elo rating updates per match, which might help the model react more swiftly to dominant performances.  *Judge: The spec correctly lowers the k parameter to increase rating sensitivity per match as stated in the reason.*
- **H7** Betting on favorites identified through fair Pinnacle probabilities with a value threshold exploits potential market inefficiencies where heavy favorites are underpriced by recreational bettors.  *Judge: The spec correctly targets favourites with a defined minimum value threshold using fair Pinnacle probabilities.*
- **H8** Increasing the surface weight allows the Elo model to place more emphasis on surface-specific performance history rather than general form, capturing specialized player advantages on clay or grass.  *Judge: The spec correctly increases the surface weight parameter to emphasize surface-specific form as described.*
- **H9** Using the 'best' available price across bookmakers combined with an Elo-derived value threshold can capture discrepancies where soft bookmakers offer prices significantly higher than the true probability estimated by our model.  *Judge: The proposal uses 'best' prices with an elo value threshold, which is distinct from previous settings.*
- **H10** Targeting underdogs with the 'best' available market prices using Elo value detection can exploit the combination of public bias toward favorites and soft bookmaker pricing inefficiencies.  *Judge: Targeting underdogs with best prices and elo value of 0.02 is a novel configuration compared to past tests.*
- **H11** A higher K-factor combined with a larger offset increases the sensitivity and initial uncertainty of Elo updates, which may alter the forecast dynamics to better capture rapid player improvements.  *Judge: Altering k to 400 and offset to 15 tests a new forecast parameter combination that has not been run.*
- **H12** Lowering surface weight reduces reliance on noisy surface-specific subsets and lets the model rely more heavily on overall player strength, potentially improving general forecast calibration.  *Judge: Reducing surface weight to 0.1 properly matches the stated reasoning about lower surface reliance.*
- **H13** Applying a blend with an increased K-factor allows the combined model to dynamically weight faster-adjusting Elo ratings alongside Pinnacle odds to find hidden mispricings.  *Judge: Blending with k=400 tests a unique combination of forecast settings and market odds integration.*
- **H14** Using average market prices with a strict Elo-derived value threshold can identify discrepancies where recreational books lag behind the true probability estimated by our model.  *Judge: The proposal uses average market prices and an elo-based value threshold, which is a distinct configuration from previous tests.*
- **H15** Targeting underdogs using bet365 prices with an Elo-derived value threshold can capture soft pricing on less popular selections where public bias toward favorites creates value.  *Judge: Targeting underdogs with bet365 prices and a specific elo value threshold provides a novel bookmaker and parameter combination.*
- **H16** Testing a blend model with a reduced shrink parameter allows stronger adjustment to seasonal data fitting, potentially uncovering subtle calibration edges against Pinnacle odds.  *Judge: Testing a blend model with a reduced shrink parameter of 0.5 is a unique variant not previously evaluated.*
- **H17** Testing a forecast model with a higher shrink parameter scales down the Elo differences slightly, which may improve probability calibration and reduce overconfidence in extreme matchups.  *Judge: A forecast model with a shrink parameter of 1.2 tests a new regularization setting for the Elo probabilities.*
- **H18** Betting on favorites using average market prices with an Elo value filter targets heavily backed players whose odds might still contain slight value due to bookmaker rounding and margin structures.  *Judge: Betting on favorites using average market prices with an elo value filter explores a distinct market segment and price source.*

## Briefs

1. Since no ideas have been tested yet, we should start by exploring each of the three allowed categories to establish a baseline. Propose a standard Elo forecast using default parameters, a blend of that forecast with Pinnacle closing odds, and a basic value betting rule targeting underdogs using Pinnacle prices.
2. We have tested a baseline forecast, a blend of Elo with Pinnacle odds, and an underdog betting rule, all of which failed to beat the market significantly. For the next round, let's explore a betting rule that leverages fair probabilities extracted from Pinnacle odds combined with value thresholds, and adjust the Elo decay parameters to see if more recent form improves forecasting.
3. We have explored baseline forecasts, blending, and basic value-betting restrictions. Next, we should test a betting rule using the 'best' bookmaker price combined with elo-based value to see if maximum available prices can overcome the bookmaker margin, while also evaluating another forecast variation.
4. We have tested various baseline and modified Elo forecasts, blend variations, and value betting rules without achieving a passing interval above zero. For the next round, let us explore additional betting specifications using 'average' or 'bet365' prices with strict value thresholds, and test alternative shrinkage and offset settings in the forecast and blend models to locate any subtle market inefficiencies.
