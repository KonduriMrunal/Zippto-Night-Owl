# 🌙 Zippto Night Owl
### Night Delivery Performance & Business Analytics

**Data Analyst – Gen AI Hackathon Project**

## 📌 Project Overview

Zippto Night Owl is a data analytics project that evaluates the business performance, customer behaviour, and financial sustainability of midnight-to-4 AM grocery delivery.

The project investigates whether night delivery creates long-term customer value or generates financial losses for the business.

Using Python, Pandas, statistical analysis, and Streamlit, the project transforms raw transactional data into actionable business insights.

## 🎯 Business Objectives

- Evaluate night delivery demand and customer behaviour.
- Identify profitability across cities and hourly periods.
- Compare night and daytime delivery performance.
- Measure the impact of free delivery using an experiment.
- Provide data-driven recommendations to improve profitability.

## 🛠️ Technology Stack

| Category | Tools |
|---|---|
| Programming | Python 3.10 |
| Data Analysis | Pandas, NumPy |
| Statistics | SciPy |
| Visualization | Plotly, Matplotlib |
| Dashboard | Streamlit |
| Development | VS Code, Jupyter Notebook |
| Version Control | Git, GitHub |

## 📁 Project Structure

```text
Zippto_Night_Owl/
│
├── data/
│   ├── raw/
│   └── processed/
│       └── dashboard_data.csv
│
├── notebooks/
│   └── 01_data_exploration.ipynb
│
├── sql/
│
├── dashboard/
│   └── app.py
│
├── reports/
│   ├── CFO_Memo.md
│   └── AI_Judgment.md
│
└── README.md
```

## 🧹 Data Cleaning and Preparation

The project performed the following data-quality operations:

- Removed 3,702 duplicate order rows.
- Standardized inconsistent city names.
- Corrected mixed UTC and IST timestamp formats.
- Removed 900 test orders.
- Separated delivered, refunded, and cancelled transactions.
- Matched all 10,005 refund records to their original delivered orders.

**Final cleaned business dataset:**
- 316,981 delivered orders.
- 10,005 refund records.
- 8,661 cancelled orders.

## 📊 Key Business Findings

| Metric | Result |
|---|---:|
| Total delivered orders | 316,981 |
| Orders since launch | 173,726 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Night on-time delivery | 80.31% |
| Night repeat customer rate | 85.72% |
| Night margin before fixed costs | ₹48.71 |
| Night margin after fixed costs | −₹21.52 |

## 🏙️ City-wise Night Profitability

| City | Margin per Night Order |
|---|---:|
| Bengaluru | −₹1.77 |
| Mumbai | −₹9.41 |
| Gurugram | −₹50.65 |
| Hyderabad | −₹52.14 |

## 🧪 Free Delivery Experiment

The experiment compared customers assigned to free delivery with customers in the control group.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned customers | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Orders per assigned customer | 0.6501 | 0.7467 |
| Average contribution margin/order | ₹61.99 | ₹37.26 |

**Key result:** Free delivery increased night-order frequency by 14.85%, but reduced contribution margin per order.

The weekly lift declined to approximately zero by Week 8.

## 📈 Interactive Dashboard

The Streamlit dashboard includes:

- City, time period, hour band, experiment group, and week filters.
- Key business performance indicators.
- Hourly and city-wise order analysis.
- Night vs Day performance comparison.
- Weekly order trends.
- City-wise night profitability.
- Free delivery experiment analysis.
- CFO executive summary.

**Live Dashboard:** [Add your deployed Streamlit URL here]

## 💡 Business Recommendation

Continue night delivery selectively, but do not expand until profitability improves.

- Prioritize Bengaluru for a controlled profitability improvement pilot.
- Review operating costs in Hyderabad and Gurugram.
- Avoid blanket free-delivery promotions.
- Monitor contribution margin and repeat customer behaviour.
- Expand only when sustainable positive contribution margin is achieved after fixed costs.

## 🤖 AI Usage and Validation

AI assisted with data cleaning, Python development, statistical analysis, dashboard development, and business interpretation.

AI-generated outputs were validated against actual dataset results. One initial experiment chart incorrectly included daytime orders; this was identified and corrected by filtering for night orders.

See `reports/AI_Judgment.md` for details.

## 🚀 How to Run the Dashboard

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate to the project:

```bash
cd Zippto_Night_Owl
```

Install dependencies:

```bash
pip install pandas numpy scipy streamlit plotly matplotlib
```

Run the dashboard:

```bash
python -m streamlit run dashboard/app.py
```

## 📄 Reports

- `reports/CFO_Memo.md` – Financial findings and business recommendations.
- `reports/AI_Judgment.md` – AI usage, validation, and limitations.

## 👨‍💻 Project Information

**Project:** Zippto Night Owl  
**Role:** Data Analyst – Gen AI  
**Project Type:** Individual Hackathon Project  
**Focus:** Data Analytics, Experimentation, Unit Economics, Business Intelligence

---

*This project uses a simulated business dataset for analytical and educational purposes.*