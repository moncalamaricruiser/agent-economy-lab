# Agent Economy Lab

Under what conditions does a budget-limited market allocate tasks better than direct routing? This lab starts with a reproducible comparison of fixed routing, routing by task type, and a procurement auction with noisy worker estimates. The workload, prices, outcomes, and budgets are synthetic.

## Reproduce the first experiment

Python 3.10+ and the standard library are sufficient.

```sh
python3 simulate.py
python3 simulate.py --noise 0.6 --quote-cost 1.0
```

The buyer scores each affordable auction bid by estimated completion probability times task value minus bid. It pays the bid for each selected attempt and pays for all three quotes, including when it awards no contract. The direct routing baselines use one fixed worker or a worker matched to task type, each conditioned on budget. The full-information reference chooses using true probabilities and pays zero quote fees. Every policy sees the same seeded tasks and underlying worker outcomes. Completion counts successes across all tasks. Buyer value deducts bids and quote costs across all tasks.

| Router | Default completion | Default buyer value per task | High-noise, high-fee buyer value |
| --- | ---: | ---: | ---: |
| Fixed worker | 40.3% | 1.71 | 1.71 |
| Matched by task type | 45.8% | 3.23 | 3.23 |
| Procurement auction | 50.8% | 2.98 | −1.41 |
| Full-information reference | 59.4% | 4.47 | 4.47 |

The default auction finished more tasks than routing by task type, while routing by type yielded more buyer value in each of five seeds. Under higher quote cost and estimate noise, the auction lost value on average. This shows how the ranking can depend on the metric and the assumed price of coordination. It is a toy model with independent tasks, known task types, fixed bid markups and no adaptive bidding. It uses simulated units and runs offline.

## Research notes

- The Contract Net Protocol formalizes task announcements, bids and awards among nodes. It supplies a useful baseline vocabulary for procurement among agents. [Smith, 1980](https://reidgsmith.com/The_Contract_Net_Protocol_Dec-1980.pdf)
- MarketBench tests whether models can estimate success and cost. Its software-task study finds miscalibration in both, motivating the noise sensitivity test above. [Fradkin and Krishnan, MarketBench](https://andreyfradkin.com/assets/marketbench.pdf)
- EcoAgent-Bench measures choices among priced actions under a budget. Its distinction between completion and economical action motivates reporting both metrics. [Wu et al., 2026 preprint](https://arxiv.org/abs/2608.05519)
- A separate preprint finds that LLM-populated double auctions can converge slowly or fail to converge. That setup addresses two-sided trading, so its results do not estimate performance of this one-sided procurement mechanism. [Struski et al., 2026 preprint](https://arxiv.org/abs/2609.02580)

Next experiment: vary quote cost and probability error independently, and add a learned routing baseline with a fixed calibration budget.
