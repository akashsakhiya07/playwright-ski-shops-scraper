from src.scraper import scrape_california_ski_shops
from loguru import logger

if __name__ == "__main__":
    logger.info(" Starting California Ski Shops Scraper...")
    try:
        scrape_california_ski_shops()
    except Exception as e:
        logger.exception(f"Scraper failed due to error: {e}")
    finally:
        logger.info(" Scraper finished running.")
