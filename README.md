# Subscription Service Analytics - Churn, Retention, and Revenue

A product analytics case study analyzing 7,043 real customer records from a subscription service to identify churn drivers, evaluate service adoption impact on retention, and deliver actionable recommendations for reducing customer attrition.

## Dataset

IBM Telco Customer Churn dataset (7,043 customers) with contract types, service subscriptions, tenure, payment methods, charges, and churn status. This is real data, not synthetic. Source: [IBM Telco Customer Churn Dataset](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv)

Source: IBM Sample Datasets (public domain)

## Business Questions

- Which contract types produce the most durable customers?
- Where in the customer lifecycle does churn concentrate?
- Which services have the strongest correlation with retention?
- Does payment method predict churn risk?
- What is the revenue impact of current churn levels?

## Analysis Sections

### 1. Churn by Contract Type
Compares churn rate, average tenure, and revenue across month-to-month, one-year, and two-year contracts.

![Churn by Contract](charts/01_churn_by_contract.png)

### 2. Churn by Tenure Cohort
Segments customers into tenure bands (0-6 months, 7-12, 13-24, 25-48, 49-72) to identify when churn risk is highest.

![Churn by Tenure](charts/02_churn_by_tenure.png)

### 3. Service Adoption vs Churn
Measures the churn rate for customers with and without each service (Online Security, Tech Support, etc.) to quantify the retention impact of service adoption.

![Service Adoption](charts/03_service_adoption_churn.png)

### 4. Payment Method vs Churn
Analyzes whether payment method correlates with churn risk, identifying potential friction points in billing.

![Payment Method](charts/04_payment_method_churn.png)

### 5. Internet Service Type vs Churn
Compares churn across DSL, fiber optic, and non-internet customers to identify product-level retention differences.

![Internet Type](charts/05_internet_type_churn.png)

### 6. Revenue Impact
Quantifies the monthly revenue lost to churn and compares average charges between active and churned customers.

![Revenue Impact](charts/06_revenue_impact.png)

## Recommendations

1. Incentivize longer contracts - the churn gap between month-to-month and annual is significant enough to justify aggressive annual pricing
2. Focus onboarding investment on the first 6 months - this is where churn concentrates
3. Bundle high-retention services into base plans - services like Online Security and Tech Support show the strongest churn reduction
4. Investigate electronic check payment friction - highest churn rate among payment methods suggests failed payments or billing issues
5. Review pricing for high-charge customers - churned customers paid more on average, suggesting a price sensitivity threshold

## Tech Stack

- Python (Pandas, NumPy, Matplotlib)
- Real-world dataset (7,043 customer records)

## How to Run

    pip3 install pandas matplotlib numpy
    python3 analyze.py

Charts are saved to the /charts directory.

## Connection to dbt Project

This dataset is the same one used in my dbt + Snowflake project (github.com/SavitaOkhuysen/saas-subscription-analytics), where the data is modeled with staging/mart architecture and tested for quality. This project provides the analytical layer: exploring the data, identifying patterns, and making business recommendations.
