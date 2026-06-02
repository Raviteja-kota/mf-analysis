"""
live_nav_fetch.py
=================
Day 1 – Tasks 4 & 5
  • Fetch live NAV for HDFC Top 100 Direct (scheme code 125497)
  • Fetch NAV for 5 key large-cap schemes
  • Parse JSON responses and save each as a raw CSV in data/raw/

Run:
    python live_nav_fetch.py

API base URL: https://api.mfapi.in/mf/<scheme_code>
"""

import json
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests


# ─────────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────────

BASE_URL = "https://api.mfapi.in/mf"
RAW_DIR  = Path("data/raw")

# Task 4 – single scheme
HDFC_TOP100 = {
    "scheme_code": 125497,
    "name": "HDFC_Top100_Direct",
}

# Task 5 – 5 key schemes
KEY_SCHEMES = [
    {"scheme_code": 119551, "name": "SBI_Bluechip_Direct"},
    {"scheme_code": 120503, "name": "ICICI_Pru_Bluechip_Direct"},
    {"scheme_code": 118632, "name": "Nippon_LargeCap_Direct"},
    {"scheme_code": 119092, "name": "Axis_Bluechip_Direct"},
    {"scheme_code": 120841, "name": "Kotak_Bluechip_Direct"},
]

REQUEST_TIMEOUT   = 15   # seconds
RETRY_LIMIT       = 3
RETRY_DELAY       = 2    # seconds between retries


# ─────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────

def section(title: str) -> None:
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def fetch_nav(scheme_code: int) -> dict | None:
    """
    Call the mfapi.in endpoint for a single scheme code.
    Returns parsed JSON dict, or None on failure.

    Response structure:
    {
        "meta": {
            "fund_house":  "HDFC Mutual Fund",
            "scheme_type": "Open Ended Schemes",
            "scheme_category": "Equity Scheme - Large Cap Fund",
            "scheme_code": 125497,
            "scheme_name": "HDFC Top 100 Fund - Direct Plan - Growth"
        },
        "data": [
            {"date": "20-06-2024", "nav": "966.4360"},
            ...
        ],
        "status": "SUCCESS"
    }
    """
    url = f"{BASE_URL}/{scheme_code}"

    for attempt in range(1, RETRY_LIMIT + 1):
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()

            if data.get("status") != "SUCCESS":
                print(f"  [WARN] API returned non-SUCCESS status for {scheme_code}: {data.get('status')}")
                return None

            return data

        except requests.exceptions.Timeout:
            print(f"  [WARN] Attempt {attempt}/{RETRY_LIMIT}: Timeout for scheme {scheme_code}")
        except requests.exceptions.HTTPError as e:
            print(f"  [WARN] Attempt {attempt}/{RETRY_LIMIT}: HTTP error {e} for scheme {scheme_code}")
        except requests.exceptions.ConnectionError:
            print(f"  [WARN] Attempt {attempt}/{RETRY_LIMIT}: Connection error for scheme {scheme_code}")
        except json.JSONDecodeError:
            print(f"  [ERROR] Could not decode JSON for scheme {scheme_code}")
            return None

        if attempt < RETRY_LIMIT:
            time.sleep(RETRY_DELAY)

    print(f"  [ERROR] All {RETRY_LIMIT} attempts failed for scheme {scheme_code}")
    return None


def parse_and_save(raw_data: dict, name: str, scheme_code: int) -> pd.DataFrame | None:
    """
    Parse the mfapi JSON response into a tidy DataFrame and save as CSV.

    Columns in output CSV:
        scheme_code, scheme_name, fund_house, scheme_category,
        scheme_type, date, nav, fetched_at
    """
    meta = raw_data.get("meta", {})
    nav_records = raw_data.get("data", [])

    if not nav_records:
        print(f"  [WARN] No NAV records returned for {name} ({scheme_code})")
        return None

    df = pd.DataFrame(nav_records)          # columns: date, nav
    df["scheme_code"]     = scheme_code
    df["scheme_name"]     = meta.get("scheme_name", "")
    df["fund_house"]      = meta.get("fund_house", "")
    df["scheme_category"] = meta.get("scheme_category", "")
    df["scheme_type"]     = meta.get("scheme_type", "")
    df["fetched_at"]      = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    # Reorder columns for readability
    df = df[[
        "scheme_code", "scheme_name", "fund_house",
        "scheme_category", "scheme_type",
        "date", "nav", "fetched_at",
    ]]

    # Type conversion
    df["nav"]  = pd.to_numeric(df["nav"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df = df.sort_values("date", ascending=False).reset_index(drop=True)

    # Save
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RAW_DIR / f"nav_{name}_{scheme_code}.csv"
    df.to_csv(csv_path, index=False)

    print(f"  ✓  Saved {len(df):,} NAV records → {csv_path}")
    print(f"     Latest NAV : {df['nav'].iloc[0]}  ({df['date'].iloc[0].date()})")
    print(f"     Oldest NAV : {df['nav'].iloc[-1]}  ({df['date'].iloc[-1].date()})")
    print(f"     Fund House : {meta.get('fund_house')}")
    print(f"     Category   : {meta.get('scheme_category')}")
    print(f"     Scheme     : {meta.get('scheme_name')}")

    return df


# ─────────────────────────────────────────────────────────────────
# TASK 4 – HDFC TOP 100 DIRECT
# ─────────────────────────────────────────────────────────────────

def task4_hdfc_top100() -> pd.DataFrame | None:
    section("TASK 4 – Fetch live NAV: HDFC Top 100 Direct (125497)")

    print(f"  Calling: GET {BASE_URL}/{HDFC_TOP100['scheme_code']}")
    raw = fetch_nav(HDFC_TOP100["scheme_code"])

    if raw is None:
        print("  [FAIL] Could not fetch data for HDFC Top 100 Direct")
        return None

    # Print raw JSON structure for inspection
    print("\n  Raw JSON structure (meta + first 3 data records):")
    preview = {
        "meta":   raw.get("meta"),
        "status": raw.get("status"),
        "data":   raw.get("data", [])[:3],
    }
    print("  " + json.dumps(preview, indent=4).replace("\n", "\n  "))

    return parse_and_save(raw, HDFC_TOP100["name"], HDFC_TOP100["scheme_code"])


# ─────────────────────────────────────────────────────────────────
# TASK 5 – 5 KEY SCHEMES
# ─────────────────────────────────────────────────────────────────

def task5_five_schemes() -> list[pd.DataFrame]:
    section("TASK 5 – Fetch NAV for 5 key large-cap schemes")

    results = []

    for scheme in KEY_SCHEMES:
        code = scheme["scheme_code"]
        name = scheme["name"]
        print(f"\n  ── {name} ({code})")
        print(f"     GET {BASE_URL}/{code}")

        raw = fetch_nav(code)
        if raw is None:
            print(f"     [FAIL] Skipping {name}")
            continue

        df = parse_and_save(raw, name, code)
        if df is not None:
            results.append(df)

        time.sleep(0.5)   # be polite to the public API

    return results


# ─────────────────────────────────────────────────────────────────
# COMBINED SUMMARY
# ─────────────────────────────────────────────────────────────────

def print_combined_summary(all_dfs: list[pd.DataFrame]) -> None:
    section("COMBINED NAV SUMMARY (all fetched schemes)")

    if not all_dfs:
        print("  No data to summarise.")
        return

    combined = pd.concat(all_dfs, ignore_index=True)

    summary = (
        combined.groupby(["scheme_code", "scheme_name"])
        .agg(
            records      = ("nav",  "count"),
            latest_nav   = ("nav",  "first"),   # already sorted desc
            oldest_nav   = ("nav",  "last"),
            latest_date  = ("date", "first"),
            oldest_date  = ("date", "last"),
        )
        .reset_index()
    )

    print(summary.to_string(index=False))

    # Save combined CSV for convenience
    combined_path = RAW_DIR / "nav_all_schemes_combined.csv"
    combined.to_csv(combined_path, index=False)
    print(f"\n  [OK] Combined CSV saved → {combined_path}  ({len(combined):,} rows)")


# ─────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────

def main() -> None:
    all_dfs: list[pd.DataFrame] = []

    # Task 4
    df_hdfc = task4_hdfc_top100()
    if df_hdfc is not None:
        all_dfs.append(df_hdfc)

    # Task 5
    dfs_five = task5_five_schemes()
    all_dfs.extend(dfs_five)

    # Summary across all fetched schemes
    print_combined_summary(all_dfs)

    section("LIVE NAV FETCH COMPLETE")
    total = len(all_dfs)
    print(f"  Successfully fetched data for {total} / {1 + len(KEY_SCHEMES)} schemes.")
    print(f"  CSVs saved in: {RAW_DIR.resolve()}/")


if __name__ == "__main__":
    main()
