# extract_gdelt.py
from pathlib import Path
from google.cloud import bigquery
import pandas as pd
from tqdm import tqdm
from datetime import datetime, timedelta
import time

# ==========================================================
# Configuration
# ==========================================================
PROJECT_ID = "helpful-kit-503118-q6"
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "datasets" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "gdelt_12_months.csv"

client = bigquery.Client(project=PROJECT_ID)

# The exact CAMEO codes we mapped earlier
CAMEO_CODES = "'080', '073', '0831', '1831', '14', '141', '145', '15', '17', '18', '19', '20', '1822', '161', '162', '163', '1631', '164', '0251', '0252', '1431', '1432', '1433', '1434', '172', '1722', '173', '174', '175', '181', '1811'"

# ==========================================================
# Resilient Month-by-Month Download
# ==========================================================
def fetch_monthly_data():
    first_chunk = True
    today = datetime.utcnow()
    
    # Loop through the last 12 months
    for i in range(12, 0, -1):
        end_date = today - timedelta(days=i*30)
        start_date = today - timedelta(days=(i-1)*30)
        
        start_str = start_date.strftime('%Y%m%d')
        end_str = end_date.strftime('%Y%m%d')
        
        print(f"\n--- Fetching data for {start_date.strftime('%B %Y')} ---")
        
        QUERY = f"""
        SELECT
            SQLDATE, EventCode, Actor1Name, Actor1CountryCode, Actor2Name, 
            Actor2CountryCode, EventBaseCode, EventRootCode, IsRootEvent,
            NumMentions, NumSources, NumArticles, AvgTone, GoldsteinScale, SOURCEURL
        FROM `gdelt-bq.gdeltv2.events`
        WHERE SQLDATE >= {start_str} AND SQLDATE < {end_str}
          AND EventCode IS NOT NULL
          AND SOURCEURL IS NOT NULL
          AND IsRootEvent = 1
          AND NumMentions >= 5
          AND EventCode IN ({CAMEO_CODES})
        """
        
        try:
            query_job = client.query(QUERY)
            # Use to_dataframe_iterable for memory efficiency
            df_iter = query_job.result().to_dataframe_iterable()
            
            for df in df_iter:
                if not df.empty:
                    df.to_csv(
                        OUTPUT_FILE,
                        mode="w" if first_chunk else "a",
                        header=first_chunk,
                        index=False
                    )
                    first_chunk = False
                    print(f"  Wrote {len(df)} rows...")
                    time.sleep(1) # Small pause to be gentle on the API
                    
        except Exception as e:
            print(f"⚠ Error fetching month {start_str}: {e}")
            print("  Retrying after 30 seconds...")
            time.sleep(30)
            # Retry logic
            query_job = client.query(QUERY)
            df_iter = query_job.result().to_dataframe_iterable()
            for df in df_iter:
                if not df.empty:
                    df.to_csv(OUTPUT_FILE, mode="a", header=False, index=False)
                    print(f"  Wrote {len(df)} rows (on retry)...")

if __name__ == "__main__":
    print("=" * 70)
    print("Starting Resilient BigQuery Extraction (Month-by-Month)...")
    print("=" * 70)
    fetch_monthly_data()
    print(f"\n✅ Extraction Completed. File saved to: {OUTPUT_FILE}")