# Data Dictionary — Bluestock Mutual Fund Analytics
> **Database:** `bluestock_mf.db` (SQLite)  
> **Schema version:** 2.0 (real data)  
> **Last updated:** 2026-06-03  
> **Owner:** Bluestock Data Engineering Team

---

## Table of Contents
1. [dim_fund](#dim_fund)
2. [dim_date](#dim_date)
3. [fact_nav](#fact_nav)
4. [fact_transactions](#fact_transactions)
5. [fact_performance](#fact_performance)
6. [fact_portfolio_holdings](#fact_portfolio_holdings)
7. [fact_benchmark](#fact_benchmark)
8. [fact_aum_by_fund_house](#fact_aum_by_fund_house)
9. [fact_sip_inflows](#fact_sip_inflows)
10. [fact_category_inflows](#fact_category_inflows)
11. [fact_folio_count](#fact_folio_count)
12. [Source Files](#source-files)
13. [Cleaning Rules Applied](#cleaning-rules-applied)

---

## dim_fund
**Description:** Master dimension for all 40 mutual fund schemes. One row per scheme.  
**Source:** `01_fund_master.csv` | **Rows:** 40

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `fund_id` | INTEGER | PK | No | Surrogate key (ETL-assigned) | `1` |
| `amfi_code` | INTEGER | UNIQUE | No | AMFI official scheme code | `119551` |
| `fund_house` | TEXT | — | No | AMC / Fund house name | `SBI Mutual Fund` |
| `scheme_name` | TEXT | — | No | Full official scheme name | `SBI Bluechip Fund - Regular Plan - Growth` |
| `category` | TEXT | — | Yes | SEBI asset class: Equity / Debt / Hybrid | `Equity` |
| `sub_category` | TEXT | — | Yes | SEBI sub-category | `Large Cap` |
| `plan` | TEXT | — | Yes | Regular or Direct plan | `Direct` |
| `benchmark` | TEXT | — | Yes | Index used as performance benchmark | `NIFTY 100 TRI` |
| `expense_ratio_pct` | REAL | — | Yes | Total Expense Ratio (%) — annual fee charged to investors | `1.54` |
| `fund_manager` | TEXT | — | Yes | Name of the fund manager | `Sohini Andani` |
| `risk_category` | TEXT | — | Yes | SEBI-mandated risk label | `Moderate` |
| `sebi_category_code` | TEXT | — | Yes | SEBI internal category code | `EC01` |
| `launch_date` | TEXT | — | Yes | Fund inception date (ISO-8601) | `2006-02-14` |

---

## dim_date
**Description:** Calendar dimension covering every date present in NAV, transaction, and benchmark data.  
**Source:** Derived from `02_nav_history_clean.csv`, `08_investor_transactions_clean.csv`, `10_benchmark_indices_clean.csv` | **Rows:** 1,296

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `date_id` | INTEGER | PK | No | Surrogate key | `1` |
| `date` | TEXT | UNIQUE | No | ISO-8601 calendar date | `2024-03-15` |
| `year` | INTEGER | — | No | 4-digit year | `2024` |
| `quarter` | INTEGER | — | No | Calendar quarter (1–4) | `1` |
| `month` | INTEGER | — | No | Month number (1–12) | `3` |
| `month_name` | TEXT | — | Yes | Full month name | `March` |
| `week` | INTEGER | — | Yes | ISO week number | `11` |
| `day_of_week` | TEXT | — | Yes | Full weekday name | `Friday` |
| `is_weekday` | INTEGER | — | Yes | 1 = Mon–Fri, 0 = Sat–Sun | `1` |

---

## fact_nav
**Description:** Daily end-of-day Net Asset Value per fund. One row per (fund, date).  
**Source:** `02_nav_history_clean.csv` | **Rows:** 46,000

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `nav_id` | INTEGER | PK | No | Auto-increment surrogate | `1` |
| `fund_id` | INTEGER | FK → dim_fund | No | Fund reference | `3` |
| `date_id` | INTEGER | FK → dim_date | No | Date reference | `42` |
| `nav` | REAL | — | No | Net Asset Value in INR. Must be > 0. | `87.4523` |

**Grain:** One row per (fund, date)

---

## fact_transactions
**Description:** Individual investor transactions — SIP instalments, lumpsum purchases, and redemptions.  
**Source:** `08_investor_transactions_clean.csv` | **Rows:** 32,778

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `tx_id` | INTEGER | PK | No | Auto-increment | `1001` |
| `investor_id` | TEXT | — | No | Anonymised investor identifier | `INV003054` |
| `fund_id` | INTEGER | FK → dim_fund | No | Fund involved | `5` |
| `date_id` | INTEGER | FK → dim_date | No | Transaction date | `310` |
| `transaction_type` | TEXT | — | No | `Sip` / `Lumpsum` / `Redemption` | `Sip` |
| `amount_inr` | REAL | — | No | Transaction value in INR. Must be > 0. | `5000` |
| `state` | TEXT | — | Yes | Indian state of investor | `Telangana` |
| `city` | TEXT | — | Yes | City of investor | `Hyderabad` |
| `city_tier` | TEXT | — | Yes | `T30` (top 30 cities) or `B30` (beyond top 30) | `T30` |
| `age_group` | TEXT | — | Yes | Investor age bracket | `26-35` |
| `gender` | TEXT | — | Yes | Investor gender | `Female` |
| `annual_income_lakh` | REAL | — | Yes | Self-reported annual income in lakhs INR | `77.1` |
| `payment_mode` | TEXT | — | Yes | UPI / NEFT / Cheque / etc. | `UPI` |
| `kyc_status` | TEXT | — | Yes | `Verified` or `Pending` | `Verified` |

**Grain:** One row per individual transaction event

---

## fact_performance
**Description:** Point-in-time performance snapshot for all 40 fund schemes.  
**Source:** `07_scheme_performance_clean.csv` | **Rows:** 40

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `perf_id` | INTEGER | PK | No | Auto-increment | `1` |
| `fund_id` | INTEGER | FK → dim_fund | No | Fund reference | `2` |
| `return_1yr_pct` | REAL | — | Yes | 1-year trailing return (%) | `12.42` |
| `return_3yr_pct` | REAL | — | Yes | 3-year CAGR (%) | `12.36` |
| `return_5yr_pct` | REAL | — | Yes | 5-year CAGR (%) | `14.45` |
| `benchmark_3yr_pct` | REAL | — | Yes | Benchmark 3Y CAGR for comparison | `11.49` |
| `alpha` | REAL | — | Yes | Excess return over benchmark | `0.87` |
| `beta` | REAL | — | Yes | Sensitivity to market movements | `0.89` |
| `sharpe_ratio` | REAL | — | Yes | Risk-adjusted return (return per unit of total risk) | `0.88` |
| `sortino_ratio` | REAL | — | Yes | Return per unit of downside risk | `1.29` |
| `std_dev_ann_pct` | REAL | — | Yes | Annualised standard deviation (volatility %) | `14.0` |
| `max_drawdown_pct` | REAL | — | Yes | Worst peak-to-trough decline (%) — negative value | `-21.7` |
| `aum_crore` | REAL | — | Yes | Assets Under Management in INR Crores | `14288` |
| `expense_ratio_pct` | REAL | — | Yes | TER (%) at time of snapshot | `1.54` |
| `morningstar_rating` | INTEGER | — | Yes | Morningstar star rating (1–5) | `4` |
| `risk_grade` | TEXT | — | Yes | Risk classification label | `Moderate` |
| `return_1yr_flag` | INTEGER | — | No | `1` if return outside −50% to +100% range | `0` |
| `expense_ratio_flag` | INTEGER | — | No | `1` if expense ratio was outside 0.1–2.5% range | `0` |

---

## fact_portfolio_holdings
**Description:** Stock-level holdings for each fund as of the portfolio date.  
**Source:** `09_portfolio_holdings_clean.csv` | **Rows:** 322

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `holding_id` | INTEGER | PK | No | Auto-increment | `1` |
| `fund_id` | INTEGER | FK → dim_fund | No | Fund reference | `1` |
| `stock_symbol` | TEXT | — | No | NSE/BSE ticker symbol | `HDFCBANK` |
| `stock_name` | TEXT | — | Yes | Full company name | `HDFC Bank Ltd` |
| `sector` | TEXT | — | Yes | Industry sector classification | `Banking` |
| `weight_pct` | REAL | — | Yes | % of fund AUM in this stock | `11.19` |
| `market_value_cr` | REAL | — | Yes | Market value of holding in INR Crores | `88.97` |
| `current_price_inr` | REAL | — | Yes | Stock price at portfolio_date | `1074.65` |
| `portfolio_date` | TEXT | — | Yes | Portfolio snapshot date (ISO-8601) | `2025-12-31` |

---

## fact_benchmark
**Description:** Daily closing values for market benchmark indices.  
**Source:** `10_benchmark_indices_clean.csv` | **Rows:** 8,050

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `bench_id` | INTEGER | PK | No | Auto-increment | `1` |
| `date_id` | INTEGER | FK → dim_date | No | Date reference | `5` |
| `index_name` | TEXT | — | No | Index identifier | `NIFTY50` |
| `close_value` | REAL | — | No | Closing level of the index | `17492.79` |

---

## fact_aum_by_fund_house
**Description:** Quarterly AUM snapshots aggregated at fund house level.  
**Source:** `03_aum_by_fund_house_clean.csv` | **Rows:** 90

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `aum_id` | INTEGER | PK | No | Auto-increment | `1` |
| `date` | TEXT | — | No | Snapshot date (quarter-end) | `2022-03-31` |
| `fund_house` | TEXT | — | No | AMC name | `SBI Mutual Fund` |
| `aum_lakh_crore` | REAL | — | Yes | AUM in lakh crore INR | `6.05` |
| `aum_crore` | REAL | — | Yes | AUM in crore INR | `605000` |
| `num_schemes` | INTEGER | — | Yes | Number of active schemes | `186` |

---

## fact_sip_inflows
**Description:** Monthly industry-wide SIP inflow metrics.  
**Source:** `04_monthly_sip_inflows_clean.csv` | **Rows:** 48

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `sip_id` | INTEGER | PK | No | Auto-increment | `1` |
| `month` | TEXT | UNIQUE | No | Month in ISO format YYYY-MM | `2024-01` |
| `sip_inflow_crore` | REAL | — | No | Total SIP inflow for the month (INR Crore) | `11517` |
| `active_sip_accounts_crore` | REAL | — | Yes | Active SIP account count in crores | `4.91` |
| `new_sip_accounts_lakh` | REAL | — | Yes | New SIP registrations that month (in lakhs) | `9.1` |
| `sip_aum_lakh_crore` | REAL | — | Yes | SIP AUM in lakh crore | `4.8` |
| `yoy_growth_pct` | REAL | — | Yes | Year-over-year growth %. NULL for first 12 months (no prior-year baseline). | `18.5` |

---

## fact_category_inflows
**Description:** Monthly net inflows by SEBI fund category.  
**Source:** `05_category_inflows_clean.csv` | **Rows:** 144

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `ci_id` | INTEGER | PK | No | Auto-increment | `1` |
| `month` | TEXT | — | No | Month in ISO format YYYY-MM | `2024-04` |
| `category` | TEXT | — | No | Fund category | `Large Cap` |
| `net_inflow_crore` | REAL | — | Yes | Net inflow (purchases minus redemptions) in INR Crore | `2413.0` |

---

## fact_folio_count
**Description:** Monthly total folio counts across industry (in crores).  
**Source:** `06_industry_folio_count_clean.csv` | **Rows:** 21

| Column | Type | PK/FK | Nullable | Description | Example |
|---|---|---|---|---|---|
| `folio_id` | INTEGER | PK | No | Auto-increment | `1` |
| `month` | TEXT | UNIQUE | No | Month in ISO format YYYY-MM | `2022-01` |
| `total_folios_crore` | REAL | — | Yes | Total folio count across all categories (crores) | `13.26` |
| `equity_folios_crore` | REAL | — | Yes | Equity fund folios (crores) | `9.28` |
| `debt_folios_crore` | REAL | — | Yes | Debt fund folios (crores) | `1.86` |
| `hybrid_folios_crore` | REAL | — | Yes | Hybrid fund folios (crores) | `0.80` |
| `others_folios_crore` | REAL | — | Yes | Other category folios (crores) | `1.33` |

---

## Source Files

| # | Raw File | Processed File | Raw Rows | Clean Rows | Key Changes |
|---|---|---|---|---|---|
| 1 | `01_fund_master.csv` | `01_fund_master_clean.csv` | 40 | 40 | `launch_date` → datetime |
| 2 | `02_nav_history.csv` | `02_nav_history_clean.csv` | 46,000 | 46,000 | Date parsed, sorted, forward-filled holidays |
| 3 | `03_aum_by_fund_house.csv` | `03_aum_by_fund_house_clean.csv` | 90 | 90 | `date` → datetime |
| 4 | `04_monthly_sip_inflows.csv` | `04_monthly_sip_inflows_clean.csv` | 48 | 48 | `month` → datetime, NULL yoy documented |
| 5 | `05_category_inflows.csv` | `05_category_inflows_clean.csv` | 144 | 144 | `month` → datetime |
| 6 | `06_industry_folio_count.csv` | `06_industry_folio_count_clean.csv` | 21 | 21 | `month` → datetime |
| 7 | `07_scheme_performance.csv` | `07_scheme_performance_clean.csv` | 40 | 40 | Return cols coerced numeric, flags added |
| 8 | `08_investor_transactions.csv` | `08_investor_transactions_clean.csv` | 32,778 | 32,778 | Date parsed, tx_type title-cased, kyc normalised |
| 9 | `09_portfolio_holdings.csv` | `09_portfolio_holdings_clean.csv` | 322 | 322 | `portfolio_date` → datetime |
| 10 | `10_benchmark_indices.csv` | `10_benchmark_indices_clean.csv` | 8,050 | 8,050 | Date parsed, sorted by index + date |

---

## Cleaning Rules Applied

### 02_nav_history
- `date` parsed to datetime (ISO-8601 format confirmed)
- Sorted by `amfi_code` + `date`
- Forward-filled missing business days per fund using `pd.date_range(freq="B")` — preserves last known NAV for market holidays

### 04_monthly_sip_inflows
- `yoy_growth_pct` is NULL for the first 12 months (Jan–Dec 2022) — this is expected since there is no prior-year baseline; values retained as NULL, documented here

### 07_scheme_performance
- Return columns coerced to numeric with `errors='coerce'`; non-parseable strings become NULL
- `return_1yr_flag = 1` set for returns outside −50% to +100% range
- `expense_ratio_flag = 1` set for TER outside SEBI-allowed 0.1%–2.5% range (0 violations found in real data)

### 08_investor_transactions
- `transaction_date` parsed to datetime
- `transaction_type` title-cased → canonical values: `Sip`, `Lumpsum`, `Redemption`
- `kyc_status` title-cased → `Verified` / `Pending`
- Amount validation: 0 rows with `amount_inr ≤ 0` found (data is clean)
- Duplicates: 0 found
