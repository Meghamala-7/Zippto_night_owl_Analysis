# Zippto Night Owl 🌙
### Night Operations & Business Performance Analysis

## 📌 Project Overview
This project analyzes Zippto's night-time delivery operations to understand order patterns, customer behavior, delivery performance, and business profitability.

Using Python for data cleaning and business analysis and Power BI for dashboard development, the project addresses 12 business questions to evaluate the performance and profitability of night orders and identify opportunities for operational improvement.

## 🎯 Business Objectives
- Analyze night vs. day order performance.
- Evaluate average order value and order contribution margin.
- Compare on-time delivery performance across time periods.
- Identify city-level GMV patterns.
- Understand night customer repeat behavior.
- Analyze refunds and data quality issues.
- Evaluate the impact of free delivery on night order volume.
- Determine whether night operations are profitable.

## 🛠️ Tools & Technologies
- **Python** – Data cleaning, validation, and analysis
- **Pandas** – Data manipulation and aggregation
- **Power BI** – Data modeling, visualization, and dashboard development
- **CSV** – Data storage and exchange
- **Jupyter Notebook / Google Colab** – Python analysis environment

## 📂 Project Structure

```text
Zippto-Night-Owl/
│
├── Python-Analysis/
│   ├── Data_Cleaning.ipynb
│   └── Q_A.ipynb
│
├── Cleaned_Datasets/
│   ├── cleaned_orders.csv
│   ├── cleaned_customers.csv
│   ├── cleaned_stores.csv
│   ├── cleaned_riders.csv
│   ├── cleaned_cost_rider_by_hour.csv
│   └── cleaned_experiment_assignment.csv
│
├── Dashboard/
│   └── Zippto_Performance_Dashboard.pbix
│
├── Report/
│   └── Zippto_Night_Owl_Project_Report.docx
│
│── Dashboard.png
│
└── README.md
```

## 📊 Key Business Findings

| Metric | Result |
|---|---:|
| Night Order Share | 13.73% |
| Night Average Order Value | ₹489.43 |
| Day Average Order Value | ₹569.45 |
| Night On-Time Delivery | 78.83% |
| Day On-Time Delivery | 67.31% |
| Night Repeat Customer Rate | 58.29% |
| Night Contribution Margin per Order | −₹0.23 |
| Day Contribution Margin per Order | ₹95.72 |
| Free Delivery Experiment Lift | 13.59% |

## 💡 Key Insights
- Night orders represent a smaller but meaningful share of total delivery demand.
- Night average order value is lower than daytime order value.
- Night deliveries show higher on-time performance than day deliveries in the analyzed dataset.
- More than half of night-order customers placed repeat orders.
- The free-delivery group recorded higher night orders per assigned user than the control group.
- Night operations are approximately at break-even, with a slight loss after accounting for fixed night store operating costs.

## 📈 Dashboard
The Power BI dashboard provides a visual overview of:
- Order volume and night order share
- City-wise GMV
- Night vs. day average order value
- Delivery performance
- Contribution margin
- Customer repeat behavior
- Free-delivery experiment performance

**Dashboard File:** `Zippto_Performance_Dashboard.pbix`

Download the PBIX file and open it using Microsoft Power BI Desktop to explore the interactive dashboard.

## 🧹 Data Cleaning & Validation
The project includes:
- Duplicate and data consistency checks
- Standardization of city names
- Timestamp conversion to Indian Standard Time
- Validation of customer, store, and rider records
- Handling of missing delivery duration values
- Identification and classification of refunds
- Preparation of datasets for analysis and dashboard modeling

## 📝 Project Deliverables
- Python notebook for data cleaning and validation
- Python notebook covering 12 business questions and their answers
- Cleaned CSV datasets
- Interactive Power BI dashboard
- Detailed project analysis report

## 🏁 Conclusion
The analysis indicates that Zippto's night operations have customer engagement and delivery performance potential but currently operate near break-even, with a slight loss after fixed operating costs.

Improving order value, optimizing operating costs, and increasing order volume could help move night operations toward sustainable profitability.

---

*Data Analyst Project | Business Analysis | Python | Power BI*
