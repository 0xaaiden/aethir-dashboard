#!/usr/bin/env python3
"""
Aethir Dashboard API Scraper
Fetches data from the Aethir protocol dashboard API and saves to JSON/CSV files.
"""

import requests
import json
import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


# Base API URL
BASE_URL = "https://dashboard-api.aethir.com"

# All API endpoints to scrape (based on the dashboard)
ENDPOINTS = {
    # Overview & General Metrics
    "overview": "/protocol/overview",
    "overview-info": "/protocol/onchain-metrics/overview-info",
    
    # Staking Metrics
    "total-staked-by-ai-device": "/protocol/total-staked-by-ai-device",
    "total-staked-by-gaming-device": "/protocol/total-staked-by-gaming-device",
    "total-staked-by-idc-device": "/protocol/total-staked-by-idc-device",
    "total-staked-by-edge-device": "/protocol/total-staked-by-edge-device",
    "total-staked-in-sophon-pool": "/protocol/total-staked-in-sophon-pool",
    "staking-info": "/protocol/onchain-metrics/staking-info",
    "staking-avg-duration": "/protocol/onchain-metrics/staking-avg-duration",
    "emission-stake-rewards": "/protocol/onchain-metrics/emission-stake-rewards",
    "historical-stake-ath": "/protocol/historical-stake-ath",
    
    # Network & Revenue Metrics
    "total-network-revenue": "/protocol/total-network-revenue",
    "historical-network-revenue": "/protocol/demand-metrics/historical-network-revenue",
    "total-on-chain-transactions": "/protocol/total-on-chain-transactions",
    
    # Compute & Rendering Metrics
    "total-computed-hours": "/protocol/total-computed-hours",
    "total-rendering-hours": "/protocol/total-rendering-hours",
    "compute-purchases": "/protocol/demand-metrics/v2/compute-purchases",
    "compute-hours-last-week": "/protocol/demand-metrics/compute-hours-last-week",
    "weekly-compute-hours": "/protocol/demand-metrics/weekly-compute-hours",
    
    # Mining & Rewards
    "total-mining-rewards-by-edge-device": "/protocol/total-mining-rewards-by-edge-device",
    "total-mining-rewards-chart-data": "/protocol/ecosystem/total-mining-rewards-chart-data",
    "rewards-distributed-to-checker-nodes": "/protocol/rewards-distributed-to-checker-nodes",
    
    # Checker Nodes
    "checker-nodes-info": "/protocol/onchain-metrics/checker-nodes-info",
    
    # Container & GPU Specs
    "gpu-info-list": "/protocol/gpu-info-list",
    "spec-statis-container": "/protocol/spec-statis-container",
    "readiness-container-percentage": "/protocol/readiness-container-percentage",
}

# Output directories
RAW_DIR = Path("data/raw")
CSV_DIR = Path("data/csv")


def setup_directories():
    """Create output directories if they don't exist."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CSV_DIR.mkdir(parents=True, exist_ok=True)


def fetch_endpoint(endpoint: str) -> Optional[Any]:
    """Fetch data from an API endpoint."""
    url = f"{BASE_URL}{endpoint}"
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Try to parse as JSON
        try:
            return response.json()
        except json.JSONDecodeError:
            # Some endpoints return plain text/numbers
            text = response.text.strip()
            try:
                return float(text)
            except ValueError:
                return text
                
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Error fetching {endpoint}: {e}")
        return None


def save_raw_json(name: str, data: Any):
    """Save raw data to JSON file."""
    filepath = RAW_DIR / f"{name}.json"
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
    print(f"  📁 Saved raw JSON: {filepath}")


def flatten_dict(d: Dict, parent_key: str = '', sep: str = '_') -> Dict:
    """Flatten a nested dictionary."""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def data_to_csv_rows(data: Any, name: str) -> tuple[List[str], List[List[Any]]]:
    """Convert data to CSV headers and rows based on its structure."""
    
    # If it's a simple scalar value
    if isinstance(data, (int, float, str)):
        return ["metric", "value"], [[name, data]]
    
    # If it's a list of dictionaries
    if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
        # Get all possible keys from all items (in case some items have different keys)
        all_keys = set()
        for item in data:
            if isinstance(item, dict):
                all_keys.update(item.keys())
        headers = sorted(list(all_keys))
        
        rows = []
        for item in data:
            if isinstance(item, dict):
                row = [item.get(key, "") for key in headers]
                rows.append(row)
        return headers, rows
    
    # If it's a single dictionary
    if isinstance(data, dict):
        # Check if it has time series data
        if "data" in data and isinstance(data["data"], list):
            return data_to_csv_rows(data["data"], name)
        
        # Flatten and convert to metric/value format
        flat = flatten_dict(data)
        return ["metric", "value"], [[k, v] for k, v in flat.items()]
    
    # If it's a list of simple values
    if isinstance(data, list):
        return ["index", "value"], [[i, v] for i, v in enumerate(data)]
    
    return [], []


def save_csv(name: str, data: Any):
    """Save data to CSV file."""
    headers, rows = data_to_csv_rows(data, name)
    
    if not headers or not rows:
        print(f"  ⚠️  Could not convert {name} to CSV (unsupported format)")
        return
    
    filepath = CSV_DIR / f"{name}.csv"
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"  📊 Saved CSV: {filepath}")


def scrape_all():
    """Scrape all endpoints and save data."""
    print("\n" + "="*60)
    print("🚀 Aethir Dashboard API Scraper")
    print("="*60)
    print(f"📅 Scrape started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Base URL: {BASE_URL}")
    print(f"📂 Output directories: {RAW_DIR}, {CSV_DIR}")
    print("="*60 + "\n")
    
    setup_directories()
    
    successful = 0
    failed = 0
    
    for name, endpoint in ENDPOINTS.items():
        print(f"\n📡 Fetching: {name}")
        print(f"   URL: {BASE_URL}{endpoint}")
        
        data = fetch_endpoint(endpoint)
        
        if data is not None:
            save_raw_json(name, data)
            save_csv(name, data)
            successful += 1
        else:
            failed += 1
    
    print("\n" + "="*60)
    print(f"✅ Scraping complete!")
    print(f"   Successful: {successful}/{len(ENDPOINTS)}")
    print(f"   Failed: {failed}/{len(ENDPOINTS)}")
    print("="*60 + "\n")
    
    return successful, failed


def get_summary() -> Dict[str, Any]:
    """Get a summary of the scraped data."""
    summary = {}
    
    for name in ENDPOINTS.keys():
        filepath = RAW_DIR / f"{name}.json"
        if filepath.exists():
            with open(filepath) as f:
                data = json.load(f)
                
            if isinstance(data, (int, float)):
                summary[name] = {"type": "scalar", "value": data}
            elif isinstance(data, list):
                summary[name] = {"type": "list", "count": len(data)}
            elif isinstance(data, dict):
                summary[name] = {"type": "object", "keys": list(data.keys())}
            else:
                summary[name] = {"type": str(type(data).__name__)}
    
    return summary


if __name__ == "__main__":
    scrape_all()
    
    print("\n📋 Data Summary:")
    print("-"*40)
    summary = get_summary()
    for name, info in summary.items():
        if info["type"] == "scalar":
            print(f"  {name}: {info['value']}")
        elif info["type"] == "list":
            print(f"  {name}: {info['count']} items")
        elif info["type"] == "object":
            print(f"  {name}: {info['keys']}")

