# Digital Advertising Spend EDA

## The Business Problem
How has digital ad spend shifted across channels over time? Which industries grew fastest? How did macro events like COVID-19 and the 2022 inflation shock reshape where budgets flow?

## Dataset
This project uses simulated data modelled on real IAB/eMarketer industry trends. To use real data:
- **IAB Internet Advertising Revenue Report** — free PDF, extract the tables manually
- **Kaggle "Digital Marketing Spend" datasets** — search on kaggle.com
- **Statista** (university access) — digital ad spend by channel

## Key Findings
1. **Online Video** has the highest CAGR (~25%) driven by YouTube, CTV, and short-form content
2. **COVID Q2 2020** caused Travel spend to drop ~75% while Healthcare surged +40% — budgets shifted within weeks
3. **Paid Search** still holds the largest share but Social is closing the gap, especially in Retail and CPG
4. **Tech and Retail** are the highest absolute spenders across every channel

## Charts

### 1. Channel Spend Evolution (2018–2024)
![Channel Evolution](images/01_channel_evolution.png)

### 2. COVID Impact by Industry (2020)
![COVID Impact](images/02_covid_impact.png)

### 3. Industry Growth Over Time
![Industry Growth](images/03_industry_growth.png)

### 4. Industry × Channel Heatmap
![Heatmap](images/04_industry_channel_heatmap.png)

### 5. Channel CAGR Comparison
![Channel CAGR](images/05_channel_cagr.png)

## How to Run
1. `pip install pandas numpy matplotlib seaborn`
2. `python eda.py`
3. Charts saved to `/outputs/`

## Tools Used
Python · pandas · numpy · matplotlib · seaborn