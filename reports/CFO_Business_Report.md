# ZIPPTO NIGHT OWL ANALYTICS
## CFO Business Performance Report

Project: Are Late-Night Orders Making or Losing Money?  
Prepared by: Yogyata  
Technology: Python, Pandas, SQL, Streamlit, Plotly  
Analysis Period: 28 September – 22 November 2026

---

## 1. Executive Summary

The analysis evaluates Zippto's late-night business profitability and the financial impact of a Free Delivery experiment.

The key finding is that late-night operations generate positive contribution before allocated store costs but become contribution-negative after including night store operating expenses.

The Free Delivery experiment increased order frequency but reduced contribution per assigned user.

Business conclusion: Growth in order volume does not necessarily translate into improved profitability.

## 2. Overall Business Performance

| Metric | Result |
|---|---:|
| Total Orders | 173,726 |
| Total Customers | 37,580 |
| Gross Merchandise Value | ₹970.04 L |
| Net Revenue | ₹229.90 L |
| Total Contribution | ₹129.85 L |
| Average Order Value | ₹558.37 |
| Contribution per Order | ₹74.74 |

## 3. Day vs Night Profitability

Night is defined as orders placed between 00:00 and 03:59 IST.

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Contribution | ₹136.99 L | -₹7.15 L |
| Contribution / Order | ₹94.88 | -₹24.36 |

Night operations are profitable before fixed store costs but lose ₹7.15 lakh after allocating night store operating expenses of ₹20.61 lakh.

CFO Insight: Night operations require targeted cost optimization rather than unconditional expansion.

## 4. City-wise Night Profitability

| City | Night Contribution / Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

Bengaluru is closest to break-even, while Hyderabad and Gurugram show the weakest night economics.

Recommendation: Prioritize Bengaluru for operational optimization and review store-level demand and operating costs in Hyderabad and Gurugram.

## 5. Free Delivery Experiment

The experiment compared a Control group with a Free Delivery treatment group.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned Users | 20,902 | 21,098 |
| Orders | 85,101 | 88,625 |
| Orders / Assigned User | 4.0714 | 4.2006 |
| Contribution / Assigned User | ₹316.41 | ₹301.97 |

### Statistical Findings

- Orders per assigned user increased by approximately 3.17%.
- The increase was statistically significant (p = 0.000115).
- Conversion improvement was not statistically significant (p = 0.890890).
- Contribution per assigned user decreased by ₹14.45, approximately 4.56%.
- The decrease was statistically significant (p = 0.000004).

CFO Insight: Free Delivery increased ordering frequency but reduced financial contribution per assigned user.

Recommendation: Avoid unconditional Free Delivery rollout. Test targeted offers and evaluate incremental contribution rather than order volume alone.

## 6. Data Quality and Methodology

The analysis included:

- Raw order data validation and duplicate handling.
- City and timestamp standardization.
- Refund validation and reconciliation.
- Unit economics calculations.
- SQL-based business analysis.
- Statistical experiment evaluation.
- Privacy-safe aggregation for public dashboard deployment.

Contribution calculations include net revenue, rider costs, packaging costs and allocated night store costs.

## 7. Final Business Recommendations

1. Optimize night operations: Review store-level profitability and reduce operating costs.
2. Prioritize stronger markets: Use Bengaluru as the first market for night-operation optimization.
3. Review weaker cities: Investigate Hyderabad and Gurugram before expanding night capacity.
4. Target Free Delivery: Restrict promotions to customer segments where incremental contribution is positive.
5. Monitor profitability: Track contribution per order, contribution per assigned user and night store utilization.

## 8. Conclusion

Zippto's overall business generates positive contribution, but late-night operations become loss-making after allocated store expenses.

The Free Delivery experiment demonstrates that higher order frequency alone is not sufficient to justify a promotional strategy.

The business should prioritize profitable growth, operational efficiency and evidence-based experimentation.

---

Dashboard: https://zippto-night-owl-analytics-y.streamlit.app/

GitHub: https://github.com/Y-devl/zippto-night-owl-analytics

Independent portfolio analytics project. Not affiliated with Zepto.