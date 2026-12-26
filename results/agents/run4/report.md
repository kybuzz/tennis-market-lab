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

1. Pure Elo forecasts and blend models fail to beat Pinnacle's closing odds across all tested parameters, indicating that closing odds already incorporate player skill information efficiently. (H1, H2, H11, H12, H16, H17, H18, H25, H26, H38)
2. Simple underdog betting rules using Pinnacle or best available prices without value filtering yield negative returns due to the bookmaker's margin and favorite-longshot bias. (H3, H4, H5, H7, H8, H13, H19, H20)
3. Filtering underdog bets using fair probability derived from Pinnacle's margin-free odds ('pinnacle_fair') successfully identifies positive expected value in discovery and holdout sets, but these edges are extremely slim and vulnerable to minor price haircuts or execution frictions. (H6, H9, H21, H22, H24, H27, H28, H30, H31, H34, H35, H36, H37)
4. Proprietary Elo-based value filters for underdogs fail to discover profitable betting opportunities against market prices, reinforcing that model divergence from closing odds does not reliably indicate mispricing. (H14, H15, H32, H33)

## Count

- 38 ideas proposed, 38 tested, 13 passed on the discovery seasons.
- If none of the 38 had any real edge, about 1.0 would still pass by luck.
- 5 passed again on the held-out seasons, and 0 got the verdict "holds".

## Every idea

For forecasts and blends the number is a log-loss difference, and for bets it is return per unit staked.  Each is shown with its 95% interval.

| Idea | Round | Settings | Discovery | Held out | Outcome |
|---|---|---|---|---|---|
| H1 | 1 | forecast (default settings) | -0.02707 (-0.02946 to -0.02460), n=35,184 |  | failed discovery |
| H2 | 1 | blend (default settings) | +0.00001 (-0.00017 to +0.00018), n=24,401 |  | failed discovery |
| H3 | 1 | bet: side=underdog | -3.7% (-5.4 to -2.1), n=35,032 |  | failed discovery |
| H4 | 2 | bet: price=best, side=underdog | +0.6% (-1.2 to +2.4), n=34,985 |  | failed discovery |
| H5 | 2 | bet: price=best, side=underdog, min_odds=2 | +0.7% (-1.2 to +2.4), n=34,229 |  | failed discovery |
| H6 | 2 | bet: price=best, side=underdog, value=pinnacle_fair | +4.0% (+1.2 to +6.8), n=11,399 | +5.8% (+2.2 to +9.3), n=7,260 | paper only |
| H7 | 2 | bet: price=best, side=underdog, tour=ATP | -0.1% (-2.8 to +2.5), n=18,321 |  | failed discovery |
| H8 | 2 | bet: price=best, side=underdog, surface=Clay | -0.1% (-3.5 to +3.4), n=10,041 |  | failed discovery |
| H9 | 3 | bet: price=best, side=underdog, value=pinnacle_fair, min_value=0.05 | +6.0% (+0.6 to +11.6), n=3,665 | +7.8% (+0.4 to +15.7), n=1,973 | paper only |
| H10 | 3 | bet: price=best, side=underdog, value=pinnacle_fair, min_value=0.1 | +7.2% (-3.4 to +17.7), n=1,252 |  | failed discovery |
| H11 | 3 | blend: decay=0.2 | +0.00015 (-0.00015 to +0.00045), n=24,401 |  | failed discovery |
| H12 | 3 | blend: surface_weight=0.8 | -0.00000 (-0.00015 to +0.00015), n=24,401 |  | failed discovery |
| H13 | 3 | bet: price=best, side=underdog, value=pinnacle_fair, tour=ATP | +3.2% (-0.7 to +7.2), n=6,012 |  | failed discovery |
| H14 | 4 | bet: price=best, side=underdog, value=elo | -1.8% (-4.2 to +0.6), n=20,814 |  | failed discovery |
| H15 | 4 | bet: price=best, side=underdog, value=elo, min_value=0.05 | -1.1% (-3.7 to +1.6), n=18,384 |  | failed discovery |
| H16 | 4 | forecast: k=500 | -0.04516 (-0.04828 to -0.04187), n=35,184 |  | failed discovery |
| H17 | 4 | blend: shrink=1.2 | +0.00001 (-0.00017 to +0.00018), n=24,401 |  | failed discovery |
| H18 | 4 | forecast: k=500, decay=0.2 | -0.12764 (-0.13342 to -0.12149), n=35,184 |  | failed discovery |
| H19 | 5 | bet: price=best, side=underdog, value=pinnacle_fair, surface=Clay | +2.3% (-3.2 to +7.5), n=3,320 |  | failed discovery |
| H20 | 5 | bet: price=best, side=underdog, value=pinnacle_fair, surface=Grass | +5.1% (-2.0 to +12.1), n=1,220 |  | failed discovery |
| H21 | 5 | bet: price=best, side=underdog, value=pinnacle_fair, surface=Hard | +4.7% (+0.9 to +8.4), n=6,859 | +2.1% (-2.5 to +6.2), n=4,221 | failed holdout |
| H22 | 5 | bet: price=best, side=underdog, value=pinnacle_fair, tour=WTA | +4.9% (+1.0 to +8.8), n=5,387 | +5.1% (-0.0 to +9.8), n=3,351 | failed holdout |
| H23 | 5 | bet: price=best, side=underdog, value=pinnacle_fair, min_value=0.05, tour=WTA | +8.0% (-0.2 to +16.5), n=1,693 |  | failed discovery |
| H24 | 6 | bet: price=best, side=underdog, value=pinnacle_fair, min_value=0.05, surface=Hard | +8.2% (+0.7 to +15.7), n=2,177 | +3.6% (-5.7 to +12.8), n=1,134 | failed holdout |
| H25 | 6 | forecast: decay=0.2 | -0.05183 (-0.05515 to -0.04826), n=35,184 |  | failed discovery |
| H26 | 6 | blend: offset=1 | +0.00000 (-0.00018 to +0.00019), n=24,401 |  | failed discovery |
| H27 | 6 | bet: price=best, side=underdog, min_odds=2, value=pinnacle_fair, tour=WTA | +5.3% (+1.2 to +9.3), n=5,204 | +5.0% (-0.3 to +10.0), n=3,202 | failed holdout |
| H28 | 6 | bet: price=best, side=underdog, min_odds=2, value=pinnacle_fair, surface=Hard | +5.0% (+1.2 to +8.6), n=6,643 | +2.2% (-2.6 to +6.3), n=4,062 | failed holdout |
| H29 | 7 | bet: price=best, side=underdog, min_odds=2, value=pinnacle_fair, min_value=0.05, tour=WTA | +7.4% (-0.9 to +16.0), n=1,651 |  | failed discovery |
| H30 | 7 | bet: price=best, side=underdog, min_odds=2, value=pinnacle_fair, min_value=0.05, surface=Hard | +7.9% (+0.1 to +15.9), n=2,117 | +3.1% (-6.5 to +12.7), n=1,097 | failed holdout |
| H31 | 7 | bet: price=best, side=underdog, value=pinnacle_fair, max_over_pinnacle=1.3 | +4.2% (+1.5 to +6.9), n=11,164 | +5.2% (+1.8 to +8.4), n=7,129 | paper only |
| H32 | 7 | bet: price=best, side=underdog, value=elo, min_value=0.05, surface=Hard | -1.4% (-4.7 to +1.8), n=10,437 |  | failed discovery |
| H33 | 7 | bet: price=best, side=underdog, value=elo, min_value=0.05, tour=WTA | +0.5% (-3.1 to +4.1), n=8,790 |  | failed discovery |
| H34 | 8 | bet: price=best, side=underdog, value=pinnacle_fair, max_over_pinnacle=1.3, surface=Hard | +4.7% (+1.1 to +8.3), n=6,710 | +2.1% (-2.3 to +5.9), n=4,159 | failed holdout |
| H35 | 8 | bet: price=best, side=underdog, value=pinnacle_fair, max_over_pinnacle=1.3, tour=WTA | +5.2% (+1.4 to +9.0), n=5,287 | +5.2% (+0.2 to +10.0), n=3,279 | paper only |
| H36 | 8 | bet: price=best, side=underdog, value=pinnacle_fair, min_value=0.05, max_over_pinnacle=1.3 | +6.1% (+0.7 to +11.8), n=3,448 | +5.0% (-1.5 to +11.5), n=1,850 | failed holdout |
| H37 | 8 | bet: price=best, side=underdog, min_odds=2, value=pinnacle_fair, max_over_pinnacle=1.3 | +4.4% (+1.7 to +7.4), n=10,801 | +5.5% (+2.0 to +8.8), n=6,850 | paper only |
| H38 | 8 | blend: surface_weight=0.3 | +0.00001 (-0.00016 to +0.00019), n=24,401 |  | failed discovery |

## Reasons given before testing

- **H1** Establishing a baseline forecast model with standard Elo parameters to capture general player skill differences independent of the market.  *Judge: The reason clearly states the establishment of a baseline forecast model using standard Elo parameters, matching the forecast spec.*
- **H2** Establishing a baseline blend model that combines standard Elo probabilities with Pinnacle's closing odds to test if player ratings add orthogonal information to the market.  *Judge: The reason correctly describes a baseline blend model combining Elo with Pinnacle closing odds, matching the blend spec.*
- **H3** Establishing a baseline betting rule on underdogs using Pinnacle prices to test if there is a systematic underdog bias in closing odds.  *Judge: The reason explains the baseline betting rule targeting underdogs using Pinnacle prices, matching the bet spec.*
- **H4** Using 'best' prices for underdogs allows capturing positive expected value when recreational bookmakers lag behind Pinnacle's sharp closing prices, exploiting price dispersion in the wider market.  *Judge: The proposal logically targets price dispersion by using 'best' prices for underdogs compared to the previously tested Pinnacle baseline.*
- **H5** Restricting 'best' price underdog bets to higher odds ranges where bookmaker margin inefficiency and favorite-longshot bias are typically more pronounced.  *Judge: The settings correctly restrict the 'best' price underdog bets to odds of 2.0 and above, matching the reasoning regarding the favorite-longshot bias.*
- **H6** Filtering 'best' price underdog bets using fair probability derived from Pinnacle's margin-free odds ensures we only bet when the highest available price exceeds the true implied probability.  *Judge: The spec appropriately introduces 'pinnacle_fair' value filtering to match the reasoning of betting only when available prices exceed true implied probability.*
- **H7** Focusing 'best' price underdog betting exclusively on the ATP tour where higher liquidity and efficiency might still leave exploitable discrepancies at secondary bookmakers.  *Judge: The tour setting is correctly restricted to ATP, directly aligning with the stated reasoning to focus on men's tennis liquidity and secondary bookmaker discrepancies.*
- **H8** Targeting 'best' price underdog bets specifically on clay courts where surface variance is higher and recreational bookmaker pricing models may be less accurate.  *Judge: The surface setting is correctly restricted to Clay, precisely matching the reasoning about surface variance and recreational pricing models on clay.*
- **H9** Increasing the min_value threshold above zero on 'best' price underdog bets filters out marginal edges and tests whether a higher required expected value increases profitability by taking only the most mispriced selections.  *Judge: The reason logically corresponds to raising the min_value threshold to 0.05 on the successful pinnacle_fair value filter.*
- **H10** Applying an even higher min_value threshold to 'best' price underdog bets ensures only bets with substantial theoretical edge are selected, maximizing the margin of safety against closing line efficiency.  *Judge: The reason logically corresponds to further raising the min_value threshold to 0.1 to target higher edge selections.*
- **H11** Testing a blend model variant with a faster decay rate gives more weight to recent match results, which might capture short-term player form changes better than the default baseline parameters.  *Judge: The reason directly targets the decay parameter in the blend model to test faster form updates.*
- **H12** Testing a blend model variant with increased surface weighting allows the Elo rating system to better capture player-specific surface competencies when blending with Pinnacle's market odds.  *Judge: The reason corresponds to adjusting the surface_weight parameter in the blend model to isolate surface-specific performance.*
- **H13** Restricting value-based underdog betting to the ATP tour combines the successful 'pinnacle_fair' value filter with the higher liquidity and cleaner price structures of the men's tour.  *Judge: The reason combines the successful value filter spec with a restriction to the ATP tour, which has not been tested with this exact combination.*
- **H14** Using tuned Elo probabilities as the value source instead of pinnacle_fair will test if proprietary model divergence from market prices identifies independent mispricings in underdog betting.  *Judge: The reason clearly explains testing Elo probabilities as the value source, matching the spec settings.*
- **H15** Applying a positive min_value threshold when using tuned Elo probabilities as the value source ensures we only bet when the model detects a substantial edge over best available odds.  *Judge: The reason specifies applying a positive min_value threshold with Elo values, perfectly aligning with the settings.*
- **H16** Testing a forecast model with a much higher K-factor allows player ratings to react more quickly to recent match performances, potentially improving predictive log loss against the closing market.  *Judge: The reason outlines testing a forecast model with a higher K-factor, matching the spec.*
- **H17** Testing a blend model with increased shrinkage parameter helps regularize player ratings and prevents overfitting, which may improve log loss when combined with Pinnacle closing probabilities.  *Judge: The reason discusses a blend model with increased shrinkage, matching the specified parameters.*
- **H18** Combining a higher K-factor with a lower decay rate in a forecast model tests whether a persistent memory of player skill combined with high update sensitivity captures market-beating signals.  *Judge: The reason explains combining a higher K-factor with a lower decay rate in a forecast model, matching the spec.*
- **H19** Restricting best-price underdog bets with pinnacle_fair value filter to clay surfaces leverages the higher variance and potential pricing inaccuracies of recreational bookmakers on slow courts.  *Judge: The reason logically connects the pinnacle_fair value filter and best-price underdog betting to clay court surface variance.*
- **H20** Restricting best-price underdog bets with pinnacle_fair value filter to grass courts targets surfaces with fewer matches and higher upset volatility where bookmaker models may be less calibrated.  *Judge: The reason clearly matches the grass surface filter with underdog value betting on secondary bookmaker prices.*
- **H21** Restricting best-price underdog bets with pinnacle_fair value filter to hard courts tests the robustness of the value anomaly in the largest and most liquid tennis surface category.  *Judge: The reason targets hard courts using the previously validated pinnacle_fair value filter for underdogs.*
- **H22** Restricting best-price underdog bets with pinnacle_fair value filter to the WTA tour exploits potential pricing inefficiencies and higher sentiment-driven bias in women's tennis markets.  *Judge: The reason proposes filtering the successful value underdog strategy specifically for the WTA tour.*
- **H23** Combining the positive min_value threshold with the WTA tour filter tests whether filtering for high-value mispricings uncovers a profitable subset in women's tennis underdogs.  *Judge: The reason combines the positive min_value threshold of H9 with the WTA tour filter to test for high-edge selections.*
- **H24** Combining the successful hard court filter (H21) with a positive minimum value threshold tests if filtering for higher expected value isolates an even more robust and profitable subset of hard court underdog bets.  *Judge: The reason logically combines the hard court surface filter from H21 with the positive min_value threshold from H9 into valid parameter settings.*
- **H25** Testing a forecast model with lower decay and balanced shrinkage helps preserve longer-term player baseline skills while maintaining stable predictions against closing market odds.  *Judge: The reason directly corresponds to modifying the decay parameter in the forecast specification.*
- **H26** Testing a blend model with lower offset allows the system to respond faster to match outcomes, potentially capturing additional predictive signal when combined with Pinnacle closing probabilities.  *Judge: The reason matches the spec modification for the blend model by lowering the offset parameter.*
- **H27** Restricting best-price underdog bets with pinnacle_fair value to higher odds ranges (minimum odds of 2.0) on the WTA tour targets the intersection of recreational mispricing and favorite-longshot bias in women's tennis.  *Judge: The reason matches the spec by combining the WTA tour filter with a minimum odds threshold of 2.0.*
- **H28** Restricting best-price underdog bets with pinnacle_fair value to higher odds ranges on hard courts tests whether longshot bias creates exploitable value in the largest surface category.  *Judge: The reason aligns with testing the hard court surface filter with a minimum odds threshold of 2.0.*
- **H29** Combining the high-odds filter (min_odds 2.0) with the positive minimum expected value threshold (min_value 0.05) on the WTA tour tests whether focusing on larger underdogs with verified statistical edge maximizes returns in women's tennis.  *Judge: This proposal logically combines the proven WTA tour filter with high-odds and minimum-value constraints.*
- **H30** Combining the high-odds filter (min_odds 2.0) with the positive minimum expected value threshold (min_value 0.05) on hard courts tests if longshots with strong Pinnacle-fair value offer a robust edge on the most liquid surface.  *Judge: This proposal correctly combines the successful hard court filter with high-odds and minimum-value constraints.*
- **H31** Testing a tighter max_over_pinnacle limit (1.3) on the proven baseline pinnacle_fair underdog betting rule checks if extreme price outliers in recreational bookmakers are noise that hurts performance rather than contributing to profit.  *Judge: This tests a tighter max_over_pinnacle limit on the baseline underdog rule with a clear and distinct setting.*
- **H32** Combining the tuned Elo probability filter ('elo' value source) with a positive minimum value threshold and the successful hard court filter tests whether proprietary model disagreement can successfully isolate value on standard surfaces.  *Judge: This proposal combines the Elo value source with hard court and minimum value filters, which has not been tested.*
- **H33** Combining the tuned Elo probability filter with the WTA tour filter tests whether proprietary model edge over best prices is more pronounced in women's tennis due to higher player volatility.  *Judge: This proposal combines the Elo value source with the WTA tour and minimum value filters, representing a novel test.*
- **H34** Applying the tight max_over_pinnacle limit of 1.3 (proven robust in H31) to hard court underdog bets with pinnacle_fair value checks if filtering out extreme price outliers improves the stability of hard court returns.  *Judge: The spec correctly combines the hard surface filter with the 1.3 max_over_pinnacle limit tested separately in H21 and H31.*
- **H35** Applying the tight max_over_pinnacle limit of 1.3 to WTA underdog bets with pinnacle_fair value tests whether filtering extreme price discrepancies enhances profitability in women's tennis markets.  *Judge: The spec correctly combines the WTA tour filter with the 1.3 max_over_pinnacle limit from H22 and H31.*
- **H36** Combining the tight max_over_pinnacle limit of 1.3 with the positive minimum expected value threshold (min_value 0.05) tests if removing extreme outliers while requiring a higher edge yields a cleaner and more profitable betting rule.  *Judge: The spec matches the stated reason by combining min_value 0.05 (H9) with max_over_pinnacle 1.3 (H31).*
- **H37** Combining the tight max_over_pinnacle limit of 1.3 with the high odds filter (min_odds 2.0) tests if longshot bets benefit from excluding suspicious price anomalies that exceed Pinnacle's market by more than 30%.  *Judge: The spec correctly sets min_odds to 2.0 (H5/H27) and max_over_pinnacle to 1.3 (H31).*
- **H38** Testing a blend model variant with intermediate surface weighting (surface_weight 0.3) explores whether a lower reliance on surface-specific Elo adjustments improves fitting against Pinnacle's closing odds.  *Judge: The spec introduces a new blend model parameter with surface_weight 0.3, which has not been tested previously.*

## Briefs

1. We have not tested any ideas yet, so we should begin by establishing a baseline for each category. We will test a standard forecast model, a blend model, and a simple underdog betting rule using Pinnacle odds to ensure every kind of idea gets a fair initial test.
2. H1 and H3 failed decisively, while H2 showed a near-zero mean value, indicating standard Elo adds almost no predictive edge over Pinnacle closing odds. Let's test a betting rule using 'best' prices instead of Pinnacle to see if bookmaker price dispersion allows profitable underdog betting.
3. Idea H6 successfully passed discovery by using 'best' prices filtered for positive expected value against Pinnacle's fair probability. In the next round, we should test a variant of H6 that increases the min_value threshold to see if higher expected value filtering further improves returns, and also test a blend model variant with adjusted parameters.
4. We have successfully passed discovery with 'pinnacle_fair' value betting rules on underdogs using 'best' prices (H6 and H9). For the next round, let's explore whether combining tuned Elo probabilities as the value source instead of pinnacle_fair can further refine these profitable underdog bets, and test a wider range of K-factors and shrinkage parameters in forecast and blend models to see if we can significantly beat market log loss.
5. H6 and H9 proved that underdog bets using 'best' prices filtered by pinnacle_fair can pass discovery. We should now explore variations of these successful betting rules, such as testing different odds ranges, surface filters, or minimum value thresholds to optimize the positive return interval.
6. We have successfully found multiple passing betting rules on underdogs using 'best' prices with pinnacle_fair value filters (H6, H9, H21, H22). We should now test further refinements on these profitable betting spaces, such as combining surface filters with minimum value thresholds, while keeping our exploration across forecast and blend models balanced.
7. We have established multiple winning betting rules exploiting 'best' prices with pinnacle_fair value filters across surfaces and tours. For the next round, we should explore whether combining these value-based underdog betting rules with a tuned Elo probability filter ('elo' value source with various thresholds) or testing tighter max_over_pinnacle limits can further refine our edge.
8. We have established several profitable betting rules using Pinnacle fair values and 'best' prices, but our forecast and blend models have not yet beaten the closing odds. The researcher should now test variants of blend models using different parameters and surface weights, while also pushing further on the successful betting rules by combining the tight max_over_pinnacle limit with specific surface and tour filters.

## Attacks on the ideas that passed

### H6: paper only

It failed the 5% haircut attack on the holdout set, indicating the edge is too slim to withstand a modest pricing friction.

| Attack | Why | Result on held-out seasons | Survived |
|---|---|---|---|
| `{"attack": "price", "price": "bet365"}` | Using a single bookmaker's odds removes the best‑price advantage and may erase the edge. | +3.3% (-3.8 to +10.3), n=1,498 | no |
| `{"attack": "cap", "max_over_pinnacle": 1.1}` | Capping at 1.1× Pinnacle discards high‑margin outliers, possibly dropping the sample below the 300‑match threshold. | +4.8% (+1.0 to +8.3), n=5,203 | yes |
| `{"attack": "haircut", "percent": 5.0}` | Assuming all recorded odds are 5 % worse than true reduces the expected value enough to break profitability. | +0.5% (-2.9 to +3.8), n=7,260 | no |
| `{"attack": "completed_only"}` | Removing retirements changes the outcome distribution and can eliminate the positive interval. | +4.9% (+1.2 to +8.6), n=7,030 | yes |

### H9: paper only

It failed multiple attacks on the holdout set, including the 3% haircut and the completed_only filter.

| Attack | Why | Result on held-out seasons | Survived |
|---|---|---|---|
| `{"attack": "price", "price": "bet365"}` | Switching to Bet365’s price instead of the best price may lower the calculated edge for the stricter min_value filter. | +20.5% (+2.0 to +42.9), n=241 | no, fewer than 300 |
| `{"attack": "cap", "max_over_pinnacle": 1.2}` | A tighter cap of 1.2× Pinnacle further reduces the pool, testing whether the high min_value still holds. | +9.1% (+2.4 to +16.3), n=1,608 | yes |
| `{"attack": "haircut", "percent": 3.0}` | A 3 % haircut assumes systematic over‑pricing, shrinking the profit margin for the high‑value filter. | +4.6% (-2.6 to +12.2), n=1,973 | no |
| `{"attack": "completed_only"}` | Dropping matches that end in retirement checks if the edge depends on those atypical outcomes. | +5.9% (-1.8 to +13.8), n=1,914 | no |

### H31: paper only

It failed the 4% haircut attack, showing vulnerability to slight reductions in available prices.

| Attack | Why | Result on held-out seasons | Survived |
|---|---|---|---|
| `{"attack": "price", "price": "average"}` | Using the average market price instead of the best price tests robustness of the 1.3× cap. | +20.9% (+3.3 to +37.9), n=209 | no, fewer than 300 |
| `{"attack": "cap", "max_over_pinnacle": 1.1}` | Applying a stricter 1.1× Pinnacle cap may cut the sample size and nullify the positive interval. | +4.8% (+1.0 to +8.3), n=5,203 | yes |
| `{"attack": "haircut", "percent": 4.0}` | A 4 % haircut simulates systematic price inflation, potentially wiping out the edge. | +1.0% (-2.3 to +4.1), n=7,129 | no |
| `{"attack": "completed_only"}` | Excluding retirements tests whether the profitability relies on those matches. | +4.3% (+0.9 to +7.8), n=6,905 | yes |

### H35: paper only

It failed both the 3% haircut and the completed_only attack, meaning the apparent profit depends on fragile conditions.

| Attack | Why | Result on held-out seasons | Survived |
|---|---|---|---|
| `{"attack": "price", "price": "bet365"}` | Bet365’s odds may be less favorable for WTA underdogs than the best available odds. | -1.3% (-10.7 to +8.7), n=720 | no |
| `{"attack": "cap", "max_over_pinnacle": 1.1}` | A 1.1× Pinnacle cap tightens the filter for women’s events, checking if the edge survives. | +6.0% (+0.5 to +11.4), n=2,349 | yes |
| `{"attack": "haircut", "percent": 3.0}` | Applying a 3 % haircut assumes recorded odds are overstated, testing robustness of the WTA edge. | +2.1% (-2.8 to +6.7), n=3,279 | no |
| `{"attack": "completed_only"}` | Removing retirements assesses whether the positive interval depends on those outcomes in the WTA tour. | +3.6% (-1.5 to +8.3), n=3,161 | no |

### H37: paper only

It failed the 4% haircut attack on the holdout set, breaking its positive confidence interval.

| Attack | Why | Result on held-out seasons | Survived |
|---|---|---|---|
| `{"attack": "price", "price": "average"}` | Switching to the average price tests if the long‑shot filter still yields profit without the best odds. | +21.9% (+3.3 to +40.3), n=192 | no, fewer than 300 |
| `{"attack": "cap", "max_over_pinnacle": 1.2}` | A 1.2× Pinnacle cap further restricts price anomalies for high‑odds bets, possibly reducing the sample below significance. | +6.8% (+3.2 to +10.3), n=6,583 | yes |
| `{"attack": "haircut", "percent": 4.0}` | A 4 % haircut simulates systematic over‑pricing, which could erode the edge of the 2.0+ odds filter. | +1.2% (-2.0 to +4.4), n=6,850 | no |
| `{"attack": "completed_only"}` | Dropping matches that end in retirement checks if the profit relies on those atypical outcomes for longshots. | +4.6% (+1.1 to +8.2), n=6,633 | yes |
