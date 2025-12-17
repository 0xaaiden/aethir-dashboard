# Aethir Protocol Dashboard

A comprehensive data scraping and visualization solution for the Aethir decentralized GPU network.

## Features

- **Data Scraper**: Fetches data from 26 Aethir API endpoints
- **Interactive Dashboard**: Beautiful Streamlit dashboard with multiple views
- **Data Export**: Saves data in both JSON and CSV formats

## Quick Start

### 1. Setup Virtual Environment

```bash
cd /Users/azizaiden/aethir
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Scrape Data

```bash
python scraper.py
```

This will fetch data from all Aethir API endpoints and save to:
- `data/raw/` - Raw JSON files
- `data/csv/` - Converted CSV files

### 3. Run Dashboard

```bash
streamlit run dashboard.py
```

Then open http://localhost:8501 in your browser.

## Dashboard Views

### 📊 Overview
- Total Network Revenue
- On-Chain Transactions
- Computed Hours
- Rendering Hours
- Daily Rewards
- Active Devices
- Checker Node Stats

### 💰 Staking Analytics
- Staking by Device Type (AI, Gaming, IDC, Edge)
- Staking Distribution Pie Chart
- Container Staking by Specification
- Stake vs Unstake Comparison

### 🖥️ GPU Network
- 137 GPU Specifications
- TFLOPS Distribution
- Resource Pool Analysis
- Interactive Filtering
- GPU Comparison Charts

### 📈 Historical Data
- Mining Rewards Trends
- Historical Network Revenue
- Compute Purchases
- Weekly Compute Hours

### 🔍 Raw Data Explorer
- Browse all scraped data files
- View as table or JSON
- Download data as JSON/CSV

## API Endpoints Scraped

| Category | Endpoints |
|----------|-----------|
| Overview | overview, overview-info |
| Staking | total-staked-by-ai-device, gaming, idc, edge, sophon-pool, staking-info, staking-avg-duration |
| Revenue | total-network-revenue, historical-network-revenue |
| Compute | total-computed-hours, total-rendering-hours, compute-purchases, compute-hours-last-week, weekly-compute-hours |
| Mining | total-mining-rewards-by-edge-device, total-mining-rewards-chart-data |
| Network | total-on-chain-transactions, checker-nodes-info, rewards-distributed-to-checker-nodes |
| GPU | gpu-info-list, spec-statis-container, readiness-container-percentage |

## Data Summary (Latest Scrape)

| Metric | Value |
|--------|-------|
| Total Network Revenue | $143.36M |
| On-Chain Transactions | 1.91M |
| Computed Hours | 2.22B |
| Rendering Hours | 1.54B |
| Active Devices | 64,028 |
| GPU Types | 137 |
| Checker Nodes | 42,132 |
| Total Staked (ATH) | 658M |

## File Structure

```
aethir/
├── scraper.py         # Data scraping script
├── dashboard.py       # Streamlit dashboard
├── requirements.txt   # Python dependencies
├── README.md          # This file
├── venv/              # Virtual environment
└── data/
    ├── raw/           # Raw JSON data files
    └── csv/           # CSV data files
```

## Refreshing Data

You can refresh data in two ways:

1. **From Terminal**:
   ```bash
   python scraper.py
   ```

2. **From Dashboard**: Click the "🔄 Refresh Data" button in the sidebar

## Requirements

- Python 3.9+
- requests
- pandas
- streamlit
- plotly

## License

This project is for educational and research purposes only. Data is sourced from the official Aethir Dashboard API.

