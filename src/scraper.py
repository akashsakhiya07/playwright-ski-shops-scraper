from playwright.sync_api import sync_playwright
from loguru import logger
from .parsers import parse_shop_card, parse_detail_page
from .utils import save_to_csv, clean_text

BASE_URL = "https://powplanner.com"

def scrape_california_ski_shops():
    """Main scraping logic."""
    all_shops = []

    logger.info("Starting Playwright browser...")
    with sync_playwright() as p:
        # browser = p.chromium.launch(headless=True)
        browser = p.chromium.launch(headless=False, slow_mo=200)
        context = browser.new_context()
        page = context.new_page()

        # Step 1: Open main listing page
        logger.info("Opening main page...")
        page.goto(f"{BASE_URL}/california/ski-shops", wait_until="networkidle")

        # Step 2: Locate all shop cards
        cards = page.query_selector_all("div.bg-white.rounded-lg.shadow-md.overflow-hidden")
        logger.info(f"Found {len(cards)} shop cards.")

        # Step 3: Loop through each shop card
        for idx, card in enumerate(cards, start=1):
            try:
                html = card.inner_html()
                shop_data = parse_shop_card(html)
                logger.info(f"[{idx}] {shop_data['shop_name']}")

                # If shop has detail page (View Shop)
                if shop_data.get("detail_url"):
                    detail_url = BASE_URL + shop_data["detail_url"]
                    detail_page = context.new_page()
                    detail_page.goto(detail_url, wait_until="networkidle")
                    detail_html = detail_page.content()
                    detail_data = parse_detail_page(detail_html)
                    detail_page.close()

                    # Merge detail data into shop data
                    shop_data.update(detail_data)
                else:
                    # No detail page
                    shop_data.update({
                        "address": "",
                        "website": "",
                        "owner": "",
                    })

                # Basic cleanup + formatting
                shop_data["shop_name"] = clean_text(shop_data.get("shop_name"))
                shop_data["state"] = "CA"  # static since all are in California

                # Extract city and ZIP from address if possible
                addr = shop_data.get("address", "")
                if "," in addr:
                    parts = addr.split(",")
                    shop_data["city"] = clean_text(parts[1]) if len(parts) > 1 else ""
                    zip_part = parts[-1].strip().split(" ")
                    shop_data["zip"] = zip_part[-1] if len(zip_part) > 0 else ""
                else:
                    shop_data["city"] = ""
                    shop_data["zip"] = ""

                all_shops.append(shop_data)

            except Exception as e:
                logger.error(f"Error on card {idx}: {e}")

        browser.close()

    # Step 4: Save to CSV
    logger.info(f"Total shops scraped: {len(all_shops)}")
    save_to_csv(all_shops)
    logger.success("Scraping completed successfully!")
