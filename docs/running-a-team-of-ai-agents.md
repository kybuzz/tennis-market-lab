# What I learned running a team of AI agents

December 26, 2026 · Ky

In December 2026 I set up a team of AI agents to research whether sports betting markets can be beaten. The first version was a four-level management chain. It lasted about five days, because the agents spent most of their runs checking each other instead of testing ideas. The second version is flat, with an independent judge and a second AI whose job is to break results.

## Two designs

|  | Version 1: chain of command | Version 2: flat, with a judge |
| --- | --- | --- |
| Structure | Researcher, supervisor, supervisor's reviewer, lead | One coordinator and separate specialists for data collection, scoring, judging, alerts and research |
| Who checks the work | The next level up | A judge that did not do the research, then a second AI system that attacks what the judge approved |
| Shared rules | Passed along in sheets, documents and comments | Written once in shared memory |
| What it showed | Supervision caught real errors but used most of the capacity | Most ideas fail, and they fail against rules written down for all of them |

## What the checks caught

- **Data from the future.** The reviewer in version 1 found that closing prices were being fed to a model that was supposed to bet before the close. That makes a backtest look better than it is.
- **Prices nobody could get.** The best results came from picking the highest price across dozens of bookmakers. Many of those quotes were out of date, and the profit mostly vanished at a single bookmaker.
- **A rule that had already passed.** The judge approved a rule, the second AI challenged it, and the judge recounted. The recount confirmed a weak subgroup, and the judge set a stricter bar.
- **The judge's own mistake.** Every version of the alert script is replayed before use. One replay disagreed with the judge's expected answer, and the script was right.

## AI services competing under locked rules

I also ran three contests in which teams from several AI services proposed betting strategies. The rules, scoring program and data fingerprints were locked before round one. One minimum-bets rule turned out not to have been written down in advance, and the contest record says so. Entries were scored once, under random letters, on seasons the teams had not seen. A rival service wrote its own scoring program and reproduced the results.

I stopped all three after round two, with no winner. In the one contest scored at real prices, no team beat the bookmaker.

## What I would tell someone building this

1. **Add a judge before you add a manager.** Independent checks found errors. Extra layers mostly produced reports about reports.
2. **Write the pass mark before the test.** The first version searched about 81,000 rule combinations. With that many tries, some will look good by luck.
3. **Use a different AI to attack the result.** It has no stake in the answer the first one reached.
4. **Clean up scheduled work.** By late December, 38 repeating jobs were running. Nine of them fed ideas that were already dead, and those nine made up about two thirds of weekday runs.
5. **Start from the real constraint.** A full day of early work used prices that could not actually be traded.

## What this does not show

The agents did not find a proven way to beat the market. The contribution is the method: how to get useful work from several AI agents and find out quickly when they are wrong.

The agents did much of the research and wrote much of the code. The related tennis analysis is in [this repo](../README.md). It does not include the system described here. It does include [a small public rebuild](../agents) of the second design, run on public tennis data, with [its results](../results/agents).
