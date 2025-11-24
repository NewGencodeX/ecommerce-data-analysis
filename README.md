# ecommerce-data-analysis
- An e-commerce sales intelligence system 
- Cleans, merges 
  and analyzes messy e-commerce transactional datasets. 
- Generates insights with pandas, produces automated reports and customer segmentaion using RFM 
  analysis

The notebooks can nbe opened in Jupyter Notebook

The notebooks are in the order of:
exploration.ipynb - contains code that explores the dataset, checks columns, missing values, and duplicates, handles missing values and duplicates, standardize formats: dates, gender, locations, supplier names, creates new columns: revenue (price × quantity)

eda.ipynb - contains code that merge sales, customers, and products into one master dataset, computes customer lifetime value, total revenue by product, category, supplier, monthly revenue trend (pivot tables)

rfm-analysis.ipynb - contains code that implement RFM (Recency, Frequency, Monetary) using pandas, segment customers into groups (VIP, Active, At-risk, Lost), create summary tables for each segment. 

visualization.ipynb - contains code that generates clear plots: Line plot → monthly revenue trend, Bar chart → top categories & suppliers, Heatmap → revenue by location × category, Distribution plots for customer churn. Save figures in reports/figures/.

The generate_report.py script loads CSVs, cleans + merges data and outputs auto-generated summary (reports/auto_report.md).