# Credit Score ETL Pipeline

Batch processing pipeline that generates financial profiles, collects credit scores from the [Credit Score API](https://github.com/graziramacciotti/credit-score-api), and stores structured results in SQLite with automated reporting.

Part of the [Credit Score Ecosystem](https://github.com/graziramacciotti) -> a set of four connected projects demonstrating a complete data workflow.

> *Note: Variable names and API responses are in Portuguese as this project simulates the Brazilian credit scoring context.*

## Pipeline Flow

```
[Generate Profiles] → [Call API] → [Validate & Clean] → [Enrich] → [SQLite] → [Report]
```

## Ecosystem

| Project | Description |
|---------|-------------|
| [Credit Score API](https://github.com/graziramacciotti/credit-score-api) | REST API with scoring logic |
| [Credit Score Analysis](https://github.com/graziramacciotti/credit-score-analysis) | EDA and predictive modeling |
| **Credit Score ETL** (this) | Batch pipeline with SQLite |
| [Credit Score Dashboard](https://github.com/graziramacciotti/credit-score-dashboard) | Interactive Streamlit dashboard |

## Project Structure

```
credit-score-etl/
├── src/
│   ├── pipeline.py          # Main orchestrator
│   ├── extract.py           # Profile generation + API calls
│   ├── transform.py         # Validation, cleaning, enrichment
│   ├── load.py              # SQLite database operations
│   ├── report.py            # Summary report generation
│   ├── api_client.py        # API wrapper with retry logic
│   └── config.py            # Centralized configuration
├── data/                    # SQLite database (generated)
├── reports/                 # Generated summary reports
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

```bash
git clone https://github.com/graziramacciotti/credit-score-etl.git
cd credit-score-etl
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

## Usage

**Prerequisites:** The Credit Score API must be running on `http://localhost:8000`.

```bash
# Run the full pipeline
python src/pipeline.py

# Custom batch size
python src/pipeline.py --batch-size 200

# View the latest report
cat reports/summary_latest.txt
```

## Transform Steps

1. **Range validation** — removes rows with values outside expected limits
2. **Deduplication** — eliminates identical rows
3. **Risk classification** — adds risk bracket column matching API logic
4. **Debt-to-income ratio** — creates derived feature for analysis
5. **Metadata** — adds extraction timestamp and pipeline version for traceability

## Fault Tolerance

- Failed API calls are logged and skipped, the pipeline continues with partial results
- API client includes automatic retry with exponential backoff (up to 3 attempts)
- Empty extraction or transformation results in a clean exit with error message

## Tech Stack

Python, Pandas, NumPy, SQLite, Requests, Faker

## Author

Grazi Ramacciotti
- [LinkedIn](https://linkedin.com/in/graziramacciotti)
- [GitHub](https://github.com/graziramacciotti)
