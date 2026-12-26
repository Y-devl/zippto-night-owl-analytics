
# 🌙 Zippto Night Owl Analytics

### Are Late-Night Orders Making or Losing Money?

An end-to-end business analytics project evaluating late-night order profitability, city-level unit economics, customer behaviour, and the financial impact of a Free Delivery experiment.

<p align="center">

**🚀 Live Dashboard**

[Open Zippto Night Owl Analytics](https://zippto-night-owl-analytics-y.streamlit.app/)

</p>

---

## 📌 Project Overview

This project investigates whether Zippto's late-night operations are financially sustainable.

The analysis focuses on:

- Day vs Night profitability.
- City-level unit economics.
- Customer ordering behaviour.
- Refund and operational cost analysis.
- Free Delivery experiment evaluation.
- Statistical significance testing.
- Business recommendations for profitable growth.

**Analysis Period:** 28 September – 22 November 2026  
**Currency:** Indian Rupee (₹)  
**Total Analysed Orders:** 173,726

---

## 📊 Key Business Findings

### 1. Overall Business Performance

| Metric | Result |
|---|---:|
| Total Orders | 173,726 |
| Total Customers | 37,580 |
| Gross Merchandise Value | ₹970.04 L |
| Net Revenue | ₹229.90 L |
| Total Contribution | ₹129.85 L |
| Average Order Value | ₹558.37 |
| Contribution per Order | ₹74.74 |

### 2. Day vs Night Profitability

Night is defined as orders placed between 00:00 and 03:59 IST.

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Contribution | ₹136.99 L | -₹7.15 L |
| Contribution / Order | ₹94.88 | -₹24.36 |

**Key Insight:** Night operations generate positive contribution before allocated store costs but become loss-making after including night store operating expenses.

### 3. City-wise Night Profitability

| City | Contribution / Night Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

**Key Insight:** Bengaluru is closest to night-time break-even, while Hyderabad and Gurugram require greater cost optimization.

### 4. Free Delivery Experiment

The experiment compared Control and Free Delivery groups.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned Users | 20,902 | 21,098 |
| Total Orders | 85,101 | 88,625 |
| Orders / Assigned User | 4.0714 | 4.2006 |
| Contribution / Assigned User | ₹316.41 | ₹301.97 |

**Statistical Findings:**

- Orders per assigned user increased by approximately 3.17%.
- The increase was statistically significant (p = 0.000115).
- Conversion improvement was not statistically significant (p = 0.890890).
- Contribution per assigned user decreased by ₹14.45.
- The contribution decline was statistically significant (p = 0.000004).

**Business Recommendation:** Avoid unconditional Free Delivery rollout. Test targeted offers and monitor incremental contribution per assigned user.

---

## 💡 Business Recommendations

1. Optimize night operations by reviewing store-level costs and utilization.
2. Prioritize Bengaluru for night-time operational improvements.
3. Investigate high night-time losses in Hyderabad and Gurugram.
4. Use targeted Free Delivery offers instead of universal discounts.
5. Monitor contribution per order and contribution per assigned user.
6. Focus on profitable growth rather than increasing order volume alone.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Database | SQL, SQLite |
| Statistics | SciPy, Statsmodels |
| Visualization | Plotly |
| Dashboard | Streamlit |
| Development | VS Code |
| Version Control | Git, GitHub |

---

## 📁 Project Structure

```text
zippto-night-owl-analytics/
│
├── app.py
│
├── data/
│   └── public/
│       ├── public_city_hour.csv
│       ├── public_detail.csv
│       ├── public_experiment.csv
│       ├── public_summary.csv
│       └── public_weekly.csv
│
├── src/
│   ├── 06_clean_data.py
│   ├── 09_unit_economics.py
│   ├── 14_create_sqlite_database.py
│   ├── 15_run_m3_sql.py
│   ├── 16_m4_experiment_inspection.py
│   ├── 17_m4_statistical_significance.py
│   ├── 18_m4_contribution_margin.py
│   └── 19_prepare_public_dashboard_data.py
│
├── Sql/
│   └── m3_business_questions.sql
│
├── reports/
│   ├── CFO_Business_Report.md
│   └── CFO_Business_Report.pdf
│
├── requirements.txt
└── README.md
```

Raw and processed datasets are excluded from public Git tracking. Only privacy-safe aggregated datasets are published for dashboard deployment.

---

## 📄 CFO Business Report

The detailed business report includes financial performance, night-time unit economics, city comparisons, experiment results, and actionable recommendations.

- [View CFO Business Report (PDF)](reports/CFO_Business_Report.pdf)
- [View CFO Business Report (Markdown)](reports/CFO_Business_Report.md)

---

## ▶️ Run the Project Locally

### Step 1: Clone Repository

```bash
git clone https://github.com/Y-devl/zippto-night-owl-analytics.git
```

### Step 2: Navigate to Project

```bash
cd zippto-night-owl-analytics
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run Streamlit Dashboard

```bash
python -m streamlit run app.py
```

---

## 📐 Methodology

- **Night:** Orders placed between 00:00 and 03:59 IST.
- **Day:** Orders placed outside the night window.
- **Analysis Period:** 28 September – 22 November 2026.
- **Currency:** Indian Rupee (₹).
- **Net Revenue:** Goods margin after discounts and refunds, plus delivery fees.
- **Contribution:** Net revenue minus rider costs, packaging costs, and allocated night store costs.
- **Experiment:** Control vs Free Delivery.
- **Experiment Analysis:** Statistical testing of conversion, order frequency, and contribution per assigned user.

All public dashboard visualizations use aggregated data. Individual customer and order records are not displayed.

---

## 👩‍💻 Author

**Yogyata**

- GitHub: [Y-devl](https://github.com/Y-devl)
- Live Dashboard: [Zippto Night Owl Analytics](https://zippto-night-owl-analytics-y.streamlit.app/)

---

*Independent portfolio analytics project. Not affiliated with Zepto.*

**© 2026 Yogyata (Y-devl). All rights reserved.**
