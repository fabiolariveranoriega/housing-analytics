# Housing Analytics

Market analytics for Bangkok condo rentals, focused on price efficiency, demand dynamics, and negotiation leverage for housing seekers.
- Focus: Price per sqm efficiency, time-on-market dynamics, negotiation leverage
- Market: Bangkok (BKK) condo rental listings
- Tools: Python, SQL, PostgreSQL, Docker, BI dashboards
- Output: Interactive dashboards and an executive decision memo for renters


## Executive Summary & Recommendations
**[Read the Executive Memo](/dashboards/executive_memo.md)**

This memo summarizes the analysis, including:

- Price per sqm behavior for differently sized units.
- Evidence that highly underpriced units exit the market quickly, favoring frequent monitoring.
- How time on market directly translates to negotiation leverage for renters.
- Identification of Bangkok districts offering both underpricing and negotiation advantage.
- Clear guidance on where renters should focus, negotiate, or avoid.

## How this analysis would be used

- Housing seekers: Identify undervalued units and districts with strong negotiation power.
- Relocation advisors / agents: Guide clients toward value-optimized rental decisions.
- Market analysts: Understand demand, pricing uncertainty, and listing behavior.
- Product teams (housing platforms): Improve pricing guidance and search prioritization.

## Dashboard Preview

Interactive dashboards analyzing pricing efficiency, demand signals, and negotiation leverage across Bangkok districts.

### Executive Overview
<img src="images/executive_summary.png" alt="Executive Overview" style="width:100%;">

### Price Efficiency 
<img src="images/price_efficiency.png" alt="Price Efficiency" style="width:100%;">

### Negotiation Leverage
<img src="images/negotiation_leverage.png" alt="Negotiation Leverage" style="width:100%;">

## Repository Structure

```text
├── dashboards/
│   ├── figures
│   ├── executive_memo.md
│   └── hipflat.pbix
├── data/
├── sql/
│   ├── config.py
│   ├── mart_analytics_computations.py
│   ├── mart_schema.py
│   ├── raw_schema.py
│   ├── staging_data_validation.py
│   └── staging_schema.py
├── webscrape/
│   ├── webscraoe_unit_details.py
│   └── webscrape_unit_listings.py
├── images/
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Setup

### 1. Create a virtual environment and install dependencies
```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Collect housing listings data

Listings are sourced via web scraping from hipflat.

```bash
python webscrape/webscrape_unit_type.py
python webscrape/webscrape_unit_details.py
```

Outputs will be written `urls.txt`, `hipflat_listings.json`, `hipflat_listings.csv`.

### 3. Load data into PostgreSQL

#### A. Start PostgreSQL
```bash
docker compose up -d
```
#### B. Load raw schema tables
```bash
python -m sql.raw_schema
```
#### C. Load staging schema tables
```bash
python -m sql.staging_schema
```
#### D. Load mart schema tables
```bash
python -m sql.mart_schema
```

### 4. Open the BI dashboard
1. Open `dashboards/hipflat.pbix`
2. Update PostgreSQL connection if needed:
 - Host: `localhost`
 - Port: `5432`
3. Refresh the dataset
4. Dashboards will now reflect your local database state

### 5. Stopping the project
```bash
docker-compose down
```