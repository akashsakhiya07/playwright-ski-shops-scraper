import pandas as pd
from loguru import logger
from pathlib import Path
from datetime import datetime

# Logs folder create karna (agar nahi hai)
Path("logs").mkdir(exist_ok=True)
logger.add("logs/app.log", rotation="1 MB", retention="10 days")

def clean_text(text: str) -> str:
    """Removes extra whitespace and unwanted characters."""
    if not text:
        return ""
    return text.strip().replace("\n", "").replace("\r", "")

def save_to_csv(data: list[dict], filename: str = "outputs/ski_shops_CA.csv"):
    """It saves the data in CSV format."""
    if not data:
        logger.warning("No data to save.")
        return
    
    Path("outputs").mkdir(exist_ok=True)
    df = pd.DataFrame(data)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    out_file = filename.replace(".csv", f"_{timestamp}.csv")
    df.to_csv(out_file, index=False)
    logger.success(f"Data saved to {out_file}")
