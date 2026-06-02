"""
data_ingestion.py
=================
Day 1 – Tasks 1, 3, 6, 7
  • Create folder structure
  • Initialise Git repo
  • Load 10 CSV datasets, print shape / dtypes / head, note anomalies
  • Explore fund_master (unique fund houses, categories, sub-categories, risk grades)
  • Validate AMFI codes (every code in fund_master must exist in nav_history)
  • Write data-quality summary

Run:
    python data_ingestion.py
"""

import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pandas as pd
import numpy as np


# ─────────────────────────────────────────────────────────────────
# 0.  HELPERS
# ─────────────────────────────────────────────────────────────────

def run(cmd: str, check: bool = True) -> str:
    """Run a shell command and return stdout (or raise on error)."""
    result = subprocess.run(
        cmd, shell=True, text=True, capture_output=True
    )
    if check and result.returncode != 0:
        print(f"[WARN] Command failed: {cmd}\n{result.stderr.strip()}")
    return result.stdout.strip()


def section(title: str) -> None:
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


# ─────────────────────────────────────────────────────────────────
# 1.  CREATE PROJECT FOLDER STRUCTURE
# ─────────────────────────────────────────────────────────────────

def create_folder_structure(base: Path = Path(".")) -> None:
    section("TASK 1 – Create folder structure")

    folders = [
        "data/raw",
        "data/processed",
        "notebooks",
        "sql",
        "dashboard",
        "reports",
    ]

    for folder in folders:
        path = base / folder
        path.mkdir(parents=True, exist_ok=True)
        # add a .gitkeep so empty folders are tracked by Git
        gitkeep = path / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()
        print(f"  [OK] {path}/")

    print("\nFolder structure created successfully.")


# ─────────────────────────────────────────────────────────────────
# 1b.  INITIALISE GIT REPO & PUSH TO GITHUB
# ─────────────────────────────────────────────────────────────────

def init_git(remote_url: str = "") -> None:
    """
    Initialise a local Git repo (if not already done) and optionally
    add a GitHub remote.

    Parameters
    ----------
    remote_url : str
        The HTTPS or SSH URL of your GitHub repository.
        e.g. "https://github.com/<you>/<repo>.git"
        Leave blank to skip the remote step.
    """
    section("TASK 1 – Initialise Git repo")

    if not Path(".git").exists():
        run("git init")
        print("  [OK] git init")
    else:
        print("  [SKIP] .git already exists")

    # Create .gitignore
    gitignore_content = textwrap.dedent("""\
        __pycache__/
        *.py[cod]
        .env
        .venv/
        venv/
        .ipynb_checkpoints/
        *.egg-info/
        dist/
        build/
        .DS_Store
    """)
    gitignore = Path(".gitignore")
    if not gitignore.exists():
        gitignore.write_text(gitignore_content)
        print("  [OK] .gitignore created")

    if remote_url:
        existing = run("git remote", check=False)
        if "origin" not in existing:
            run(f"git remote add origin {remote_url}")
            print(f"  [OK] Remote 'origin' set to {remote_url}")
        else:
            print("  [SKIP] Remote 'origin' already exists")

        # Initial commit + push
        run("git add -A")
        run('git commit -m "Day 1: Data ingestion complete"')
        run("git branch -M main")
        run("git push -u origin main")
        print("  [OK] Pushed to GitHub")
    else:
        print(
            "\n  NOTE: No remote URL provided.\n"
            "  To push later, run:\n"
            "      git remote add origin https://github.com/<you>/<repo>.git\n"
            "      git add -A\n"
            '      git commit -m "Day 1: Data ingestion complete"\n'
            "      git push -u origin main"
        )


# ─────────────────────────────────────────────────────────────────
# 3.  LOAD 10 CSV DATASETS
# ─────────────────────────────────────────────────────────────────

# ── Edit this list to match your actual CSV file names ──────────
CSV_FILES = [
    "fund_master.csv",
    "nav_history.csv",
    "scheme_details.csv",
    "amc_master.csv",
    "portfolio_holdings.csv",
    "benchmark_returns.csv",
    "fund_performance.csv",
    "sip_returns.csv",
    "category_returns.csv",
    "risk_metrics.csv",
]
# ─────────────────────────────────────────────────────────────────

ANOMALY_LOG: list[str] = []


def check_anomalies(df: pd.DataFrame, name: str) -> list[str]:
    """Return a list of anomaly strings found in df."""
    issues = []

    # Missing values
    null_counts = df.isnull().sum()
    null_cols = null_counts[null_counts > 0]
    if not null_cols.empty:
        for col, cnt in null_cols.items():
            pct = 100 * cnt / len(df)
            issues.append(f"  ⚠  {name}: '{col}' has {cnt} nulls ({pct:.1f}%)")

    # Duplicate rows
    dupes = df.duplicated().sum()
    if dupes:
        issues.append(f"  ⚠  {name}: {dupes} fully duplicate row(s)")

    # Numeric columns with negative values (flag for inspection)
    for col in df.select_dtypes(include=[np.number]).columns:
        neg = (df[col] < 0).sum()
        if neg:
            issues.append(f"  ⚠  {name}: '{col}' contains {neg} negative value(s)")

    # Object columns that look like they should be numeric
    for col in df.select_dtypes(include="object").columns:
        sample = df[col].dropna().head(100)
        converted = pd.to_numeric(sample, errors="coerce")
        if converted.notna().mean() > 0.9:
            issues.append(
                f"  ⚠  {name}: '{col}' is stored as object but appears numeric"
            )

    return issues


def load_datasets(raw_dir: Path = Path("data/raw")) -> dict[str, pd.DataFrame]:
    section("TASK 3 – Load CSV datasets")

    dataframes: dict[str, pd.DataFrame] = {}

    for csv_name in CSV_FILES:
        csv_path = raw_dir / csv_name
        print(f"\n{'─'*60}")
        print(f"  FILE: {csv_path}")

        if not csv_path.exists():
            print(f"  [SKIP] File not found – place it in {raw_dir}/")
            continue

        try:
            df = pd.read_csv(csv_path, low_memory=False)
            dataframes[csv_name] = df

            # .shape
            print(f"  shape   : {df.shape}")

            # .dtypes
            print("  dtypes  :")
            for col, dtype in df.dtypes.items():
                print(f"            {col:40s} {dtype}")

            # .head()
            print("  head(3) :")
            print(df.head(3).to_string(index=False))

            # anomaly detection
            issues = check_anomalies(df, csv_name)
            if issues:
                ANOMALY_LOG.extend(issues)
                for issue in issues:
                    print(issue)
            else:
                print("  ✓  No obvious anomalies detected")

        except Exception as exc:
            print(f"  [ERROR] Could not read {csv_name}: {exc}")

    return dataframes


# ─────────────────────────────────────────────────────────────────
# 6.  EXPLORE FUND MASTER
# ─────────────────────────────────────────────────────────────────

def explore_fund_master(df_fund: pd.DataFrame) -> None:
    section("TASK 6 – Explore fund_master")

    # Column name mapping – update these keys if your CSV uses different names
    COL_FUND_HOUSE    = next((c for c in df_fund.columns if "fund_house"   in c.lower() or "amc"       in c.lower()), None)
    COL_CATEGORY      = next((c for c in df_fund.columns if "category"     in c.lower()), None)
    COL_SUB_CATEGORY  = next((c for c in df_fund.columns if "sub_category" in c.lower() or "subcategory" in c.lower()), None)
    COL_RISK          = next((c for c in df_fund.columns if "risk"         in c.lower()), None)
    COL_SCHEME_CODE   = next((c for c in df_fund.columns if "scheme_code"  in c.lower() or "amfi"       in c.lower()), None)

    for label, col in [
        ("Fund Houses",     COL_FUND_HOUSE),
        ("Categories",      COL_CATEGORY),
        ("Sub-Categories",  COL_SUB_CATEGORY),
        ("Risk Grades",     COL_RISK),
    ]:
        if col:
            unique_vals = df_fund[col].dropna().unique()
            print(f"\n  {label} ({len(unique_vals)} unique)  [column: '{col}']")
            for v in sorted(unique_vals):
                print(f"    • {v}")
        else:
            print(f"\n  [WARN] Could not find column for '{label}'")

    # AMFI Scheme Code structure explanation
    if COL_SCHEME_CODE:
        sample_codes = df_fund[COL_SCHEME_CODE].dropna().head(5).tolist()
        print(f"\n  AMFI Scheme Code structure  [column: '{COL_SCHEME_CODE}']")
        print("  ─────────────────────────────────────────────────────")
        print("  AMFI codes are numeric identifiers assigned by AMFI to every")
        print("  registered mutual-fund scheme in India.")
        print("  • 6-digit codes are typical (e.g. 119551, 120503).")
        print("  • The first digits broadly identify the AMC/fund house.")
        print("  • Each share-class / plan (Direct vs Regular, Growth vs IDCW)")
        print("    gets its own unique code.")
        print(f"  Sample codes from fund_master: {sample_codes}")
    else:
        print("\n  [WARN] Could not identify scheme-code column in fund_master")


# ─────────────────────────────────────────────────────────────────
# 7.  VALIDATE AMFI CODES
# ─────────────────────────────────────────────────────────────────

def validate_amfi_codes(
    df_fund: pd.DataFrame,
    df_nav: pd.DataFrame,
    report_dir: Path = Path("reports"),
) -> None:
    section("TASK 7 – Validate AMFI codes")

    # Auto-detect scheme-code columns
    def find_code_col(df: pd.DataFrame) -> str | None:
        for c in df.columns:
            if "scheme_code" in c.lower() or "amfi" in c.lower() or "code" in c.lower():
                return c
        return None

    fund_code_col = find_code_col(df_fund)
    nav_code_col  = find_code_col(df_nav)

    if not fund_code_col or not nav_code_col:
        print(
            f"  [WARN] Could not find scheme-code columns.\n"
            f"         fund_master columns : {list(df_fund.columns)}\n"
            f"         nav_history columns : {list(df_nav.columns)}"
        )
        return

    fund_codes = set(df_fund[fund_code_col].dropna().astype(str))
    nav_codes  = set(df_nav[nav_code_col].dropna().astype(str))

    missing_in_nav  = fund_codes - nav_codes   # in master but no NAV history
    extra_in_nav    = nav_codes  - fund_codes   # in NAV history but not in master

    print(f"  fund_master  – unique codes : {len(fund_codes)}")
    print(f"  nav_history  – unique codes : {len(nav_codes)}")
    print(f"  Missing in nav_history      : {len(missing_in_nav)}")
    print(f"  Extra in nav_history        : {len(extra_in_nav)}")

    if missing_in_nav:
        print(f"\n  Codes in fund_master but MISSING from nav_history (first 20):")
        for code in sorted(missing_in_nav)[:20]:
            print(f"    • {code}")

    # ── Data Quality Summary ─────────────────────────────────────
    summary_lines = [
        "DATA QUALITY SUMMARY – Day 1",
        "=" * 50,
        "",
        "1. AMFI Code Validation",
        f"   • fund_master codes    : {len(fund_codes)}",
        f"   • nav_history codes    : {len(nav_codes)}",
        f"   • Missing in nav_history : {len(missing_in_nav)}",
        f"   • Extra in nav_history   : {len(extra_in_nav)}",
        "",
        "2. Anomalies Across All CSVs",
    ]

    if ANOMALY_LOG:
        summary_lines += ANOMALY_LOG
    else:
        summary_lines.append("   No anomalies detected.")

    summary_lines += [
        "",
        "3. Recommendations",
        "   • Investigate any missing AMFI codes before analysis.",
        "   • Convert object columns that are numerically typed.",
        "   • Address null values via imputation or exclusion as appropriate.",
        "   • Remove or flag fully duplicate rows.",
    ]

    summary_text = "\n".join(summary_lines)
    print("\n" + summary_text)

    report_path = report_dir / "data_quality_summary.txt"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(summary_text, encoding="utf-8")
    print(f"\n  [OK] Data quality summary saved to {report_path}")


# ─────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────

def main() -> None:
    base = Path(".")

    # Task 1 – folder structure
    create_folder_structure(base)

    # Task 1 – git init  (pass your GitHub URL here if you have one)
    # e.g. init_git("https://github.com/yourname/mf-analysis.git")
    init_git(remote_url="")

    # Task 3 – load CSVs
    dataframes = load_datasets(raw_dir=base / "data" / "raw")

    # Tasks 6 & 7 require fund_master and nav_history to be loaded
    df_fund = dataframes.get("fund_master.csv")
    df_nav  = dataframes.get("nav_history.csv")

    if df_fund is not None:
        explore_fund_master(df_fund)
    else:
        print("\n  [SKIP] fund_master.csv not found – skipping Task 6")

    if df_fund is not None and df_nav is not None:
        validate_amfi_codes(df_fund, df_nav, report_dir=base / "reports")
    else:
        print("\n  [SKIP] fund_master.csv or nav_history.csv missing – skipping Task 7")

    section("ALL TASKS COMPLETE")
    print("  Next step: run  python live_nav_fetch.py")


if __name__ == "__main__":
    main()
