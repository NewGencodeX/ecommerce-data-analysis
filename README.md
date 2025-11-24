# ecommerce-data-analysis
- An e-commerce sales intelligence system 
- Cleans, merges 
  and analyses messy e-commerce transactional datasets. 
- Generates insights with pandas, produces automated reports and customer segmentation using RFM 
  analysis

The notebooks can be opened in Jupyter Notebook

The notebooks are in the order of:
exploration.ipynb - contains code that explores the dataset, checks columns, missing values, and duplicates, handles missing values and duplicates, standardises formats: dates, gender, locations, supplier names, creates new columns: revenue (price × quantity)

eda.ipynb - contains code that merges sales, customers, and products into one master dataset, computes customer lifetime value, total revenue by product, category, supplier, and monthly revenue trend (pivot tables)

rfm-analysis.ipynb - contains code that implements RFM (Recency, Frequency, Monetary) using pandas, segments customers into groups (VIP, Active, At-risk, Lost), and creates summary tables for each segment. 

visualization.ipynb - contains code that generates clear plots: Line plot → monthly revenue trend, Bar chart → top categories & suppliers, Heatmap → revenue by location × category, Distribution plots for customer churn. Save figures in reports/figures/.

The generate_report.py script loads CSVs, cleans + merges data and outputs an auto-generated summary (reports/auto_report.md).
