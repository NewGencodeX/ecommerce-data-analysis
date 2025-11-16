import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# Load datasets
customers_data = pd.read_csv("C:/Users/Dell/Documents/ecommerce-data-analysis/data/customers.csv")
products_data = pd.read_csv("C:/Users/Dell/Documents/ecommerce-data-analysis/data/products.csv")
sales_data = pd.read_csv("C:/Users/Dell/Documents/ecommerce-data-analysis/data/sales.csv")



# Standardize text data: capitalize and strip whitespace
customers_data['location'] = customers_data['location'].str.title().str.strip()
customers_data['gender'] = customers_data['gender'].str.title().str.strip()
products_data['category'] = products_data['category'].str.title().str.strip()
products_data['supplier'] = products_data['supplier'].str.title().str.strip()
products_data['name'] = products_data['name'].str.strip().str.title()
products_data = products_data.rename(columns={'name': 'product_name'})



# Merging datasets
merged_data = pd.merge(sales_data, products_data, how="left", on="product_id")
merged_data = pd.merge(merged_data, customers_data, how="left", on="customer_id")
merged_data = merged_data.sort_values(by='customer_id').reset_index(drop=True)


# coalesce and ensure numeric
merged_data['price'] = merged_data['price_x'].combine_first(merged_data['price_y'])
merged_data['price'] = pd.to_numeric(merged_data['price'], errors='coerce')

# drop the redundant columns
merged_data = merged_data.drop(columns=['price_x', 'price_y'])


# Calculate revenue
merged_data['revenue'] = merged_data['price'] * merged_data['quantity']

# Calculate customer lifetime value
merged_data['customer_lifetime_value'] = merged_data.groupby('customer_id')['revenue'].transform('sum')

# Calculate days since last purchase
merged_data["timestamp_last"] = merged_data.groupby('customer_id')['timestamp'].transform("max")
merged_data["timestamp_last"] = pd.to_datetime(merged_data["timestamp_last"])
merged_data['timestamp'] = pd.to_datetime(merged_data['timestamp'])

reference = merged_data["timestamp"].max()

merged_data['days_since_last_purchase'] = (reference - merged_data["timestamp_last"]).dt.days


# Calculate total revenue by product, supplier, and category
merged_data["products_total_revenue"] = merged_data.groupby('product_name')['revenue'].transform('sum')
merged_data["supplier_total_revenue"] = merged_data.groupby('supplier')['revenue'].transform('sum')
merged_data["category_total_revenue"] = merged_data.groupby('category')['revenue'].transform('sum')

# Extract relevant columns for the report
revenue_generated = merged_data[["products_total_revenue", "supplier_total_revenue", "category_total_revenue"]]

top_cat = merged_data.groupby('category')['revenue'].sum().sort_values(ascending=False)
# Plot top categories by revenue
plt.figure(figsize=(10,6))
top_cat.plot(kind='bar')
plt.title("Top Categories by Revenue")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/Top Categories.png")
plt.close()

# Plot top suppliers by revenue
top_sup = merged_data.groupby('supplier')['revenue'].sum().sort_values(ascending=False).head(10)

plt.figure(figsize=(10,6))
top_sup.plot(kind='bar')
plt.title("Top Suppliers by Revenue (Top 10)")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/Top Suppliers.png")
plt.close()


# Monthly sales trend analysis
merged_data['timestamp'] = pd.to_datetime(merged_data['timestamp'])
merged_data['month'] = merged_data['timestamp'].dt.to_period('M')

monthly_trend = merged_data.pivot_table(
    values='revenue',
    index='month',
    aggfunc='sum'
)
monthly_trend.plot(kind='line', figsize=(12,6), title='Monthly Revenue Trend')
plt.xlabel('Month')
plt.ylabel('Total Revenue')
plt.grid()

# RFM Analysis
reference = merged_data["timestamp"].max() + pd.Timedelta(days=1)

columns = ["product_id", "customer_id", "timestamp", "revenue"]
df_dataset = merged_data[columns]

# Calculate RFM metrics
rfm_dataset = df_dataset.groupby("customer_id").agg({
    "timestamp": lambda x: (reference - x.max()).days,
    "customer_id": "count",
    "revenue": "sum"
}).rename(columns={
    "timestamp": "Recency",
    "customer_id": "Frequency",
    "revenue": "Monetary"
})

# Assign RFM scores
r = pd.qcut(rfm_dataset['Recency'], 5, labels=[5,4,3,2,1])
f = pd.qcut(rfm_dataset['Frequency'], 5, labels=[1,2,3,4,5])
m = pd.qcut(rfm_dataset['Monetary'], 5, labels=[1,2,3,4,5])
rfm_dataset = rfm_dataset.assign(R=r.values, F=f.values, M=m.values)
rfm_dataset['RFM_Score'] = rfm_dataset[['R','F','M']].sum(axis=1)

# Define customer status based on RFM scores
def check_status(r, f, m):
    if (r >= 4) and (f >= 4) and (m >= 4):
        return 'VIP'
    elif r >= 3:
        return 'Active'
    elif (r <= 2) and (f >= 3 or m >= 3):
        return 'At Risk'
    else:
        return 'Lost'

rfm_dataset['Customer_Status'] = rfm_dataset.apply(
    lambda x: check_status(x['R'], x['F'], x['M']), axis=1
)

# Segment customers based on RFM analysis
VIP_customers = rfm_dataset[rfm_dataset['Customer_Status'] == 'VIP']

active_customers = rfm_dataset[rfm_dataset['Customer_Status'] == 'Active']

at_risk_customers = rfm_dataset[rfm_dataset['Customer_Status'] == 'At Risk']

lost_customers = rfm_dataset[rfm_dataset['Customer_Status'] == 'Lost']

# Summary statistics for each customer segment
segment_summary = rfm_dataset.reset_index().groupby('Customer_Status').agg(
    num_customers = ('customer_id','nunique'),
    avg_recency = ('Recency','mean'),
    avg_frequency = ('Frequency','mean'),
    avg_monetary = ('Monetary','mean'),
    total_revenue = ('Monetary','sum')
).sort_values('total_revenue', ascending=False)


# Churn analysis: customers with no purchases in the last 90 days
last_purchase_days = (
    merged_data.groupby('customer_id')["days_since_last_purchase"]
      .max()
      .reset_index()
)

last_purchase_days['is_churn'] = (last_purchase_days["days_since_last_purchase"] > 90).astype(int)
merged_data = merged_data.merge(last_purchase_days[['customer_id', 'is_churn']], on='customer_id', how='left')


merged_data['timestamp_last'] = pd.to_datetime(merged_data['timestamp_last'])

monthly_churn = (
    merged_data.groupby(  merged_data['timestamp_last'].dt.to_period('M'))['is_churn']
      .sum()
      .reset_index()
)

# Convert Period → Timestamp for plotting
monthly_churn['timestamp_last'] = monthly_churn['timestamp_last'].dt.to_timestamp()

# Plot churn over time
plt.figure(figsize=(12,6))
plt.plot(monthly_churn['timestamp_last'], monthly_churn['is_churn'])

plt.title("Customer Churn Over Time")
plt.xlabel("Month")
plt.ylabel("Number of Churned Customers")
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig("C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/churn_over_time.png")
plt.close()

# Heatmap of revenue by location and category
pivot = merged_data.pivot_table(
    values='revenue',
    index='location',
    columns='category',
    aggfunc='sum',
    fill_value=0
)

# Plot heatmap
plt.figure(figsize=(12, 6))
plt.imshow(pivot.values, aspect='auto', cmap='plasma')
plt.xticks(range(len(pivot.columns)), list(pivot.columns), rotation=45)
plt.yticks(range(len(pivot.index)), list(pivot.index))
plt.colorbar(label="Total Revenue")
plt.title("Revenue Heatmap by Location and Category")
plt.savefig("C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/Revenue Heatmap.png")
plt.tight_layout()


# Generate report
reports = """
Customer Segmentation Report
============================
This report provides insights into customer behavior and segmentation based on RFM analysis.
Customer Segments:
- VIP Customers: {VIP_customers}
- Active Customers: {active_customers}
- At Risk Customers: {at_risk_customers}
- Lost Customers: {lost_customers}

Summary Statistics by Customer Segment:
{segment_summary}

Monthly Revenue Trend and Churn Analysis:
- Monthly revenue trends and customer churn patterns have been visualized in the accompanying charts.
""" .format(
    VIP_customers=len(VIP_customers),
    active_customers=len(active_customers),
    at_risk_customers=len(at_risk_customers),
    lost_customers=len(lost_customers),
    segment_summary=segment_summary.to_string()
)
plots = [
    "C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/monthly_rev_trend.png",
    "C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/Top Categories.png",
    "C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/Top Suppliers.png",
    "C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/churn_over_time.png",
    "C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/figures/Revenue Heatmap.png"
]       

with open("C:/Users/Dell/Documents/ecommerce-data-analysis/visualization/reports/auto_report.md", "w") as file:
    file.write(reports)
    for plot in plots:
        file.write(f"\n[See Figure: {plot}]\n")