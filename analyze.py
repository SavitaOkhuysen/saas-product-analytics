import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import os

plt.style.use('seaborn-v0_8-whitegrid')
COLORS = ['#2E4057', '#048A81', '#8B5CF6', '#F59E0B', '#EF4444', '#3B82F6']
os.makedirs('charts', exist_ok=True)

def save_chart(fig, name):
    fig.savefig(f'charts/{name}.png', dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f"  Saved charts/{name}.png")

# Load data
df = pd.read_csv('data/customer_churn_data.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)
df['is_churned'] = df['Churn'] == 'Yes'

print("=" * 60)
print("SUBSCRIPTION SERVICE - PRODUCT ANALYTICS REPORT")
print(f"Dataset: {len(df):,} customers")
print("=" * 60)

# ============================================================
# 1. OVERALL METRICS
# ============================================================
print("\n1. OVERALL METRICS")
print("-" * 40)
total = len(df)
churned = df['is_churned'].sum()
active = total - churned
churn_rate = churned / total * 100
mrr = df[~df['is_churned']]['MonthlyCharges'].sum()
print(f"  Total customers: {total:,}")
print(f"  Active: {active:,} | Churned: {churned:,}")
print(f"  Overall churn rate: {churn_rate:.1f}%")
print(f"  Current MRR: ${mrr:,.2f}")

# ============================================================
# 2. CHURN BY CONTRACT TYPE
# ============================================================
print("\n2. CHURN BY CONTRACT TYPE")
print("-" * 40)

contract = df.groupby('Contract').agg(
    total=('customerID', 'count'),
    churned=('is_churned', 'sum'),
    avg_tenure=('tenure', 'mean'),
    avg_monthly=('MonthlyCharges', 'mean')
).reset_index()
contract['churn_rate'] = (contract['churned'] / contract['total'] * 100).round(1)
contract['avg_tenure'] = contract['avg_tenure'].round(1)
contract['avg_monthly'] = contract['avg_monthly'].round(2)
contract = contract.sort_values('churn_rate', ascending=False)
print(contract.to_string(index=False))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
bars1 = ax1.bar(contract['Contract'], contract['churn_rate'],
                color=[COLORS[4], COLORS[3], COLORS[1]], alpha=0.85, edgecolor='white')
ax1.set_ylabel('Churn Rate (%)', fontsize=12)
ax1.set_title('Churn Rate by Contract Type', fontsize=14, fontweight='bold', pad=15)
for bar, val in zip(bars1, contract['churn_rate']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8,
             f'{val}%', ha='center', fontsize=11, fontweight='bold')

bars2 = ax2.bar(contract['Contract'], contract['avg_tenure'],
                color=[COLORS[4], COLORS[3], COLORS[1]], alpha=0.85, edgecolor='white')
ax2.set_ylabel('Avg Tenure (months)', fontsize=12)
ax2.set_title('Average Tenure by Contract Type', fontsize=14, fontweight='bold', pad=15)
for bar, val in zip(bars2, contract['avg_tenure']):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
             f'{val}', ha='center', fontsize=11, fontweight='bold')
plt.tight_layout()
save_chart(fig, '01_churn_by_contract')

# ============================================================
# 3. CHURN BY TENURE COHORT
# ============================================================
print("\n3. CHURN BY TENURE COHORT")
print("-" * 40)

df['tenure_cohort'] = pd.cut(df['tenure'],
    bins=[0, 6, 12, 24, 48, 72],
    labels=['0-6 mo', '7-12 mo', '13-24 mo', '25-48 mo', '49-72 mo'],
    include_lowest=True)

tenure = df.groupby('tenure_cohort', observed=True).agg(
    total=('customerID', 'count'),
    churned=('is_churned', 'sum'),
    avg_monthly=('MonthlyCharges', 'mean')
).reset_index()
tenure['churn_rate'] = (tenure['churned'] / tenure['total'] * 100).round(1)
print(tenure.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(tenure['tenure_cohort'].astype(str), tenure['churn_rate'],
              color=COLORS[0], alpha=0.85, edgecolor='white')
ax.set_xlabel('Tenure Cohort', fontsize=12)
ax.set_ylabel('Churn Rate (%)', fontsize=12)
ax.set_title('Churn Rate by Customer Tenure', fontsize=14, fontweight='bold', pad=15)
for bar, val in zip(bars, tenure['churn_rate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8,
            f'{val}%', ha='center', fontsize=11, fontweight='bold')
plt.tight_layout()
save_chart(fig, '02_churn_by_tenure')

# ============================================================
# 4. SERVICE ADOPTION vs CHURN
# ============================================================
print("\n4. SERVICE ADOPTION vs CHURN")
print("-" * 40)

services = ['OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
            'TechSupport', 'StreamingTV', 'StreamingMovies']

service_data = []
for svc in services:
    with_svc = df[df[svc] == 'Yes']
    without_svc = df[df[svc] != 'Yes']
    churn_with = with_svc['is_churned'].mean() * 100
    churn_without = without_svc['is_churned'].mean() * 100
    service_data.append({
        'service': svc,
        'users_with': len(with_svc),
        'churn_with': round(churn_with, 1),
        'users_without': len(without_svc),
        'churn_without': round(churn_without, 1),
        'churn_reduction': round(churn_without - churn_with, 1)
    })

svc_df = pd.DataFrame(service_data).sort_values('churn_reduction', ascending=False)
print(svc_df.to_string(index=False))

fig, ax = plt.subplots(figsize=(12, 6))
x = range(len(svc_df))
width = 0.35
ax.bar([i - width/2 for i in x], svc_df['churn_with'], width,
       label='With Service', color=COLORS[1], alpha=0.85)
ax.bar([i + width/2 for i in x], svc_df['churn_without'], width,
       label='Without Service', color=COLORS[4], alpha=0.85)
ax.set_xticks(x)
ax.set_xticklabels(svc_df['service'], rotation=30, ha='right')
ax.set_ylabel('Churn Rate (%)', fontsize=12)
ax.set_title('Churn Rate: With vs Without Each Service', fontsize=14, fontweight='bold', pad=15)
ax.legend(fontsize=11)
plt.tight_layout()
save_chart(fig, '03_service_adoption_churn')

# ============================================================
# 5. PAYMENT METHOD vs CHURN
# ============================================================
print("\n5. PAYMENT METHOD vs CHURN")
print("-" * 40)

payment = df.groupby('PaymentMethod').agg(
    total=('customerID', 'count'),
    churned=('is_churned', 'sum'),
    avg_monthly=('MonthlyCharges', 'mean')
).reset_index()
payment['churn_rate'] = (payment['churned'] / payment['total'] * 100).round(1)
payment = payment.sort_values('churn_rate', ascending=False)
print(payment.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(payment['PaymentMethod'], payment['churn_rate'],
               color=[COLORS[4], COLORS[3], COLORS[1], COLORS[0]], alpha=0.85, edgecolor='white')
ax.set_xlabel('Churn Rate (%)', fontsize=12)
ax.set_title('Churn Rate by Payment Method', fontsize=14, fontweight='bold', pad=15)
for bar, val in zip(bars, payment['churn_rate']):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
            f'{val}%', va='center', fontsize=11, fontweight='bold')
plt.tight_layout()
save_chart(fig, '04_payment_method_churn')

# ============================================================
# 6. INTERNET TYPE vs CHURN
# ============================================================
print("\n6. INTERNET SERVICE TYPE vs CHURN")
print("-" * 40)

internet = df.groupby('InternetService').agg(
    total=('customerID', 'count'),
    churned=('is_churned', 'sum'),
    avg_monthly=('MonthlyCharges', 'mean')
).reset_index()
internet['churn_rate'] = (internet['churned'] / internet['total'] * 100).round(1)
internet = internet.sort_values('churn_rate', ascending=False)
print(internet.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 6))
bars = ax.bar(internet['InternetService'], internet['churn_rate'],
              color=[COLORS[4], COLORS[3], COLORS[1]], alpha=0.85, edgecolor='white')
ax.set_ylabel('Churn Rate (%)', fontsize=12)
ax.set_title('Churn Rate by Internet Service Type', fontsize=14, fontweight='bold', pad=15)
for bar, val in zip(bars, internet['churn_rate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8,
            f'{val}%', ha='center', fontsize=11, fontweight='bold')
plt.tight_layout()
save_chart(fig, '05_internet_type_churn')

# ============================================================
# 7. REVENUE IMPACT OF CHURN
# ============================================================
print("\n7. REVENUE IMPACT OF CHURN")
print("-" * 40)

churned_mrr = df[df['is_churned']]['MonthlyCharges'].sum()
active_mrr = df[~df['is_churned']]['MonthlyCharges'].sum()
avg_churned_value = df[df['is_churned']]['MonthlyCharges'].mean()
avg_active_value = df[~df['is_churned']]['MonthlyCharges'].mean()

print(f"  Monthly revenue from active customers: ${active_mrr:,.2f}")
print(f"  Monthly revenue lost to churn: ${churned_mrr:,.2f}")
print(f"  Avg monthly charge (churned): ${avg_churned_value:.2f}")
print(f"  Avg monthly charge (active): ${avg_active_value:.2f}")

fig, ax = plt.subplots(figsize=(8, 6))
labels = ['Active MRR', 'Lost to Churn']
values = [active_mrr, churned_mrr]
bars = ax.bar(labels, values, color=[COLORS[1], COLORS[4]], alpha=0.85, edgecolor='white', width=0.5)
ax.set_ylabel('Monthly Revenue ($)', fontsize=12)
ax.set_title('Revenue: Active vs Lost to Churn', fontsize=14, fontweight='bold', pad=15)
for bar, val in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 500,
            f'${val:,.0f}', ha='center', fontsize=12, fontweight='bold')
plt.tight_layout()
save_chart(fig, '06_revenue_impact')

# ============================================================
# 8. SUMMARY AND RECOMMENDATIONS
# ============================================================
print("\n" + "=" * 60)
print("SUMMARY AND RECOMMENDATIONS")
print("=" * 60)

best_contract = contract.loc[contract['churn_rate'].idxmin()]
worst_contract = contract.loc[contract['churn_rate'].idxmax()]
best_service = svc_df.iloc[0]
worst_payment = payment.iloc[0]

print(f"\nKey Findings:")
print(f"  1. Contract type is the strongest churn predictor:")
print(f"     - {worst_contract['Contract']}: {worst_contract['churn_rate']}% churn")
print(f"     - {best_contract['Contract']}: {best_contract['churn_rate']}% churn")
print(f"  2. New customers (0-6 months) churn at the highest rate")
print(f"  3. {best_service['service']} has the largest churn reduction effect ({best_service['churn_reduction']}% lower)")
print(f"  4. {worst_payment['PaymentMethod']} has the highest churn ({worst_payment['churn_rate']}%)")
print(f"  5. Churned customers had higher avg monthly charges (${avg_churned_value:.2f} vs ${avg_active_value:.2f})")

print(f"\nRecommendations:")
print(f"  1. INCENTIVIZE longer contracts - the churn gap between month-to-month")
print(f"     and annual is massive. Offer discounts for annual commitment.")
print(f"  2. FOCUS onboarding on first 6 months - this is where most churn happens.")
print(f"     Invest in early engagement and value demonstration.")
print(f"  3. BUNDLE {best_service['service']} into base plans - it has the strongest")
print(f"     retention correlation. Making it default could reduce churn significantly.")
print(f"  4. INVESTIGATE electronic check payments - highest churn rate suggests")
print(f"     potential friction or failed payment issues. Auto-pay migration could help.")
print(f"  5. REVIEW pricing for high-charge customers - churned customers paid more on")
print(f"     average, suggesting a price sensitivity threshold worth investigating.")

print(f"\n{'=' * 60}")
print(f"Analysis complete. 6 charts saved to /charts directory.")
print(f"{'=' * 60}")
