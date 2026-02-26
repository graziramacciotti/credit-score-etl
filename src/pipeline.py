"""
Credit Score ETL Pipeline — main orchestrator.

Runs the full pipeline: Extract → Transform → Load → Report.

Usage:
    python src/pipeline.py
    python src/pipeline.py --batch-size 200
"""

import argparse
import logging
import sys
import time

from api_client import CreditScoreAPI
from config import API_BASE_URL, BATCH_SIZE, DB_PATH
from extract import extract_scores
from transform import transform
from load import load_to_database
from report import generate_report, save_report

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("pipeline")


def run_pipeline(batch_size: int) -> None:
    start = time.time()
    logger.info("Starting pipeline with batch_size=%d", batch_size)

    # 1. Extract
    logger.info("— EXTRACT —")
    api = CreditScoreAPI(API_BASE_URL)

    if not api.health_check():
        logger.error("API not reachable at %s. Is it running?", API_BASE_URL)
        sys.exit(1)

    raw_df = extract_scores(api, batch_size)

    if raw_df.empty:
        logger.error("No data extracted. Aborting.")
        sys.exit(1)

    # 2. Transform
    logger.info("— TRANSFORM —")
    clean_df = transform(raw_df)

    if clean_df.empty:
        logger.error("All rows removed during transformation. Aborting.")
        sys.exit(1)

    # 3. Load
    logger.info("— LOAD —")
    inserted = load_to_database(clean_df, DB_PATH)

    # 4. Report
    logger.info("— REPORT —")
    report = generate_report(clean_df, inserted)
    report_path = save_report(report)

    elapsed = time.time() - start
    logger.info("Pipeline complete in %.1f seconds", elapsed)
    logger.info("Report: %s", report_path)
    print("\n" + report)


def main():
    parser = argparse.ArgumentParser(description="Credit Score ETL Pipeline")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=BATCH_SIZE,
        help=f"Number of profiles to process (default: {BATCH_SIZE})",
    )
    args = parser.parse_args()
    run_pipeline(args.batch_size)


if __name__ == "__main__":
    main()
