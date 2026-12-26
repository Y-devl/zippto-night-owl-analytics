# ZIPPTO NIGHT OWL ANALYTICS
## CFO Business Performance Report

**Project:** Are Late-Night Orders Making or Losing Money?  
**Prepared by:** Yogyata  
**Technology:** Python, Pandas, SQL, SQLite, SciPy, Statsmodels, Streamlit, Plotly  
**Analysis Period:** 28 September – 22 November 2026  
**Dashboard:** https://zippto-night-owl-analytics-y.streamlit.app/  
**GitHub:** https://github.com/Y-devl/zippto-night-owl-analytics

---

# 1. CFO Executive Memo

**To:** Chief Financial Officer, Zippto  
**Subject:** Late-Night Profitability and Free Delivery Experiment

### Key findings

- Zippto recorded **173,726 delivered orders** since launch, generating total contribution of approximately **₹129.85 lakh**.
- Day operations generated **₹94.88 contribution per order**, compared with a loss of **₹24.36 per night order** after allocating night store operating costs.
- Night operations generated positive contribution before fixed night store costs, but incurred a total loss of approximately **₹7.15 lakh** after allocating ₹20.61 lakh in night store costs.
- The Free Delivery group generated **14.85% more night orders per assigned user**, but contribution per assigned user decreased by approximately **4.56%** compared with control.

### Financial decision

Do not expand night operations uniformly across all cities, and do not introduce unconditional Free Delivery.

Prioritize operational optimization in Bengaluru, investigate the weaker night economics in Hyderabad and Gurugram, and test targeted promotions where incremental contribution can be demonstrated.

### Recommended actions

1. Review store-level utilization and night operating costs.
2. Optimize night operations in Bengaluru before wider expansion.
3. Investigate Hyderabad and Gurugram's negative night contribution.
4. Restrict Free Delivery to customer segments with positive incremental contribution.
5. Monitor contribution per order and per assigned user alongside order growth.

**CFO conclusion:** Profitable growth should take priority over order volume alone.

---

# 2. Overall Business Performance

| Metric | Result |
|---|---:|
| Total Delivered Orders | 173,726 |
| Total Customers | 37,580 |
| Gross Merchandise Value | ₹970.04 L |
| Net Revenue | ₹229.90 L |
| Total Contribution | ₹129.85 L |
| Average Order Value | ₹558.37 |
| Contribution per Order | ₹74.74 |

---

# 3. Day vs Night Profitability

Night is defined as orders placed between 00:00 and 03:59 IST.

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Contribution | ₹136.99 L | -₹7.15 L |
| Contribution per Order | ₹94.88 | -₹24.36 |

Night operations are profitable before allocated fixed store costs but become loss-making after allocating night store operating expenses of ₹20.61 lakh.

**CFO Insight:** Night operations require targeted cost optimization rather than unconditional expansion.

---

# 4. City-wise Night Profitability

| City | Night Contribution per Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

Bengaluru is closest to break-even, while Hyderabad and Gurugram show the weakest night economics.

**Recommendation:** Prioritize Bengaluru for night-operation optimization and review store-level demand and operating costs in Hyderabad and Gurugram.

---

# 5. Free Delivery Experiment

The experiment compared a Control group with a Free Delivery treatment group.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned Users | 20,902 | 21,098 |
| Orders | 85,101 | 88,625 |
| Orders per Assigned User | 4.0714 | 4.2006 |
| Contribution per Assigned User | ₹316.41 | ₹301.97 |

### Statistical Findings

- Orders per assigned user increased by approximately 3.17%.
- The increase was statistically significant (p = 0.000115).
- Conversion improvement was not statistically significant (p = 0.890890).
- Contribution per assigned user decreased by ₹14.45, approximately 4.56%.
- The decrease was statistically significant (p = 0.000004).

**CFO Insight:** Free Delivery increased ordering frequency but reduced financial contribution per assigned user.

**Recommendation:** Avoid unconditional Free Delivery rollout. Test targeted offers and evaluate incremental contribution rather than order volume alone.

---

# 6. Answers to All 12 Business Questions

All answers below use the cleaned analysis and the problem statement's definitions. The SQL question references correspond to the numbered questions in `Sql/m3_business_questions.sql`.

| # | Business Question | Answer | Query / Analysis Reference |
|---:|---|---|---|
| 1 | How many delivered orders remain after cleaning across all 16 weeks? | **316,981** | SQL Q1; `src/06_clean_data.py` |
| 2 | What is net GMV by city since launch, ranked? | Bengaluru ₹3.21 Cr; Mumbai ₹2.92 Cr; Gurugram ₹1.70 Cr; Hyderabad ₹1.68 Cr | SQL Q2 |
| 3 | What share of delivered orders since launch are night orders? | **16.89%** | SQL Q3 |
| 4 | What is the average order value for night and day orders? | Night ₹475.08; Day ₹575.30 | SQL Q4 |
| 5 | What is the on-time delivery percentage for night and day? | Night 80.31%; Day 66.58% | SQL Q5 |
| 6 | What is contribution per order for night and day, including night store costs? | Night -₹24.36; Day ₹94.88 | SQL Q6; `src/09_unit_economics.py` |
| 7 | Which city has the most negative night contribution per order? | **Hyderabad (-₹54.67 per order)** | SQL Q7 |
| 8 | What percentage of night customers placed at least two night orders? | **85.72%** | SQL Q8 |
| 9 | What is the refunded GMV as a percentage of GMV for night and day? | Night 2.72%; Day 1.81% | SQL Q9 |
| 10 | How many duplicate order rows were removed? | **3,702** | SQL Q10; `src/06_clean_data.py` |
| 11 | How many raw order rows have timestamps in UTC? | **102,224** | SQL Q11; timestamp validation |
| 12 | What are night orders per assigned user in Free Delivery and Control, and the percentage lift? | Free Delivery 0.7467; Control 0.6501; **+14.85% lift** | SQL Q12; M4 experiment analysis |

### Interpretation

The results indicate that night operations account for a meaningful share of delivered orders but generate negative contribution after store operating costs. The Free Delivery experiment also demonstrates that increased order frequency does not automatically improve customer-level profitability.

---

# 7. Data Quality and Methodology

The analysis included:

- Raw order data validation and duplicate handling.
- City and timestamp standardization.
- Test-order exclusion.
- Refund validation and reconciliation.
- Delivered-order cleaning.
- Unit economics calculations.
- SQL-based business analysis.
- Statistical experiment evaluation.
- Privacy-safe aggregation for public dashboard deployment.

### Contribution calculation

Contribution is calculated using:

**Contribution = Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost**

Net revenue accounts for goods gross margin, discounts, delivery fees and refund adjustments.

Night store costs are allocated across the relevant store-night periods, including the treatment of store-nights with no orders.

### Key analysis definitions

- Night: Orders placed from 00:00 to before 04:00 IST.
- Day: All other hours.
- Since launch: Orders placed on or after 28 September 2026, 00:00 IST.
- Duplicate order rows: 3,702 normal duplicate order rows removed; exact duplicates are included in this total.
- Experiment lift: Percentage difference in night orders per assigned user between Free Delivery and Control.

### Reproducibility references

- SQL questions: `Sql/m3_business_questions.sql`
- SQL execution: `src/15_run_m3_sql.py`
- Data cleaning: `src/06_clean_data.py`
- Unit economics: `src/09_unit_economics.py`
- Experiment statistical analysis: `src/17_m4_statistical_significance.py`
- Experiment contribution analysis: `src/18_m4_contribution_margin.py`
- Public dashboard data preparation: `src/19_prepare_public_dashboard_data.py`

---

# 8. Final Business Recommendations

1. **Optimize night operations:** Review store-level profitability and reduce operating costs.
2. **Prioritize stronger markets:** Use Bengaluru as the first market for night-operation optimization.
3. **Review weaker cities:** Investigate Hyderabad and Gurugram before expanding night capacity.
4. **Target Free Delivery:** Restrict promotions to customer segments where incremental contribution is positive.
5. **Monitor profitability:** Track contribution per order, contribution per assigned user and night store utilization.

---

# 9. Conclusion

Zippto's overall business generates positive contribution, but late-night operations become loss-making after allocated store expenses.

The Free Delivery experiment demonstrates that higher order frequency alone is not sufficient to justify a promotional strategy.

The business should prioritize profitable growth, operational efficiency and evidence-based experimentation.

---

## Project Links

- [Live Streamlit Dashboard](https://zippto-night-owl-analytics-y.streamlit.app/)
- [GitHub Repository](https://github.com/Y-devl/zippto-night-owl-analytics)
- [CFO Business Report PDF](https://github.com/Y-devl/zippto-night-owl-analytics/blob/main/reports/CFO_Business_Report.pdf)
