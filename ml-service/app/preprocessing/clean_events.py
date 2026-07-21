import pandas as pd
from pathlib import Path

# ==========================================
# Dynamic Pathing Configuration
# ==========================================
PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = PROJECT_ROOT / "datasets" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "datasets" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

RAW_FILE = RAW_DIR / "gdelt_12_months.csv"
CLEAN_FILE = PROCESSED_DIR / "gdelt_clean.csv"
TRAINING_READY_FILE = PROCESSED_DIR / "gdelt_training_ready.csv"


def basic_cleaning(df):
    print("Running basic cleaning...")
    
    df = df.drop_duplicates(subset=["SOURCEURL"])
    
    critical_columns = ["SQLDATE", "EventCode", "SOURCEURL"]
    df = df.dropna(subset=critical_columns)
    
    df["Actor1Name"] = df["Actor1Name"].fillna("Unknown")
    df["Actor2Name"] = df["Actor2Name"].fillna("Unknown")
    df["Actor1CountryCode"] = df["Actor1CountryCode"].fillna("UNK")
    df["Actor2CountryCode"] = df["Actor2CountryCode"].fillna("UNK")
    
    df["SQLDATE"] = pd.to_datetime(df["SQLDATE"].astype(str), format="%Y%m%d", errors="coerce")
    df = df.dropna(subset=["SQLDATE"])
    
    df = df[df["NumArticles"] > 0]
    df = df[df["NumMentions"] > 0]
    
    df = df[~((df["Actor1Name"] == "Unknown") & (df["Actor2Name"] == "Unknown"))]
    df = df[~((df["Actor1CountryCode"] == "UNK") & (df["Actor2CountryCode"] == "UNK"))]
    
    text_columns = ["Actor1Name", "Actor2Name"]
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()
        
    df = df[df["SOURCEURL"].str.startswith(("http://", "https://"), na=False)]
    df = df.sort_values(by="SQLDATE").reset_index(drop=True)
    
    df.to_csv(CLEAN_FILE, index=False)
    print(f"✅ Basic cleaning complete. Saved to {CLEAN_FILE.name}. Rows: {len(df)}")
    return df

def advanced_cleaning(df):
    print("\nRunning advanced cleaning and CAMEO mapping...")
    
    # Ensure EventCode is string and clean up any float decimals or whitespace
    df["EventCode"] = df["EventCode"].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
    
    # Pad with leading zero if it's 2 digits (e.g., "80" -> "080")
    df["EventCode"] = df["EventCode"].apply(lambda x: x.zfill(3) if len(x) == 2 else x)

    CAMEO_MAPPING = {
        "080": "natural_disaster", "073": "natural_disaster", "0831": "natural_disaster", "1831": "natural_disaster",
        "14": "geopolitical", "141": "geopolitical", "145": "geopolitical", "15": "geopolitical", 
        "17": "geopolitical", "18": "geopolitical", "19": "geopolitical", "20": "geopolitical", 
        "1822": "geopolitical", "161": "geopolitical", "162": "geopolitical", "163": "geopolitical", 
        "1631": "geopolitical", "164": "geopolitical", "0251": "geopolitical", "0252": "geopolitical",
        "1431": "labor_strike", "1432": "labor_strike", "1433": "labor_strike", "1434": "labor_strike",
        "172": "port_congestion", "1722": "transport_delay", "173": "transport_delay", 
        "174": "transport_delay", "175": "transport_delay", "181": "transport_delay", "1811": "transport_delay"
    }
    
    df["risk_type"] = df["EventCode"].map(CAMEO_MAPPING)
    df["label_source"] = "cameo_mapping_v2"
    df = df.dropna(subset=["risk_type"])

    # Un-scrapeable Domain Filtering
    BAD_DOMAINS = ["youtube.com", "youtu.be", "wsj.com", "bloomberg.com", "ft.com", "reuters.com", ".pdf", ".jpg", ".png"]
    df = df[~df["SOURCEURL"].str.contains('|'.join(BAD_DOMAINS), case=False, na=False)]

    # High-Impact Media Threshold & Root Event
    df = df[df["NumMentions"] >= 5]
    if "IsRootEvent" in df.columns:
        df = df[df["IsRootEvent"] == 1]

    # ==========================================
    # Safe Stratified Sampling (Avoids Pandas groupby bug)
    # ==========================================
    SAMPLE_SIZE = 2000
    sampled_parts = []
    for risk, group in df.groupby('risk_type'):
        sampled_parts.append(group.sample(n=min(len(group), SAMPLE_SIZE), random_state=42))
    
    df = pd.concat(sampled_parts).reset_index(drop=True)

    # Schema Alignment for async scraper
    if "Title" not in df.columns:
        df["Title"] = "GDELT Supply Chain Event"
        
    df = df.rename(columns={"SOURCEURL": "SourceURL"})
    
    if pd.api.types.is_datetime64_any_dtype(df["SQLDATE"]):
        df["SQLDATE"] = df["SQLDATE"].dt.strftime("%Y%m%d")

    print(f"\n✅ Advanced cleaning complete. Final rows to scrape: {len(df)}")
    print("\nFinal class distribution:")
    print(df["risk_type"].value_counts())

    df.to_csv(TRAINING_READY_FILE, index=False)
    print(f"\n✅ Saved to {TRAINING_READY_FILE}")

if __name__ == "__main__":
    print(f"Loading raw GDELT data from: {RAW_FILE}")
    try:
        # FIX: Read EventCode as string to prevent mixed-type warning and leading zero loss
        raw_df = pd.read_csv(RAW_FILE, dtype={"EventCode": str, "EventBaseCode": str, "EventRootCode": str})
    except FileNotFoundError:
        print(f"❌ Error: {RAW_FILE.name} not found.")
        exit()
        
    cleaned_df = basic_cleaning(raw_df)
    advanced_cleaning(cleaned_df)