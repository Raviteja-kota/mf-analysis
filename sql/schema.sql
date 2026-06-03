-- =============================================================
--  Bluestock Mutual Fund Analytics — SQLite Star Schema
--  File   : schema.sql
--  DB     : bluestock_mf.db
--  Date   : 2026-06-03
-- =============================================================
PRAGMA foreign_keys = ON;

-- ─────────────────────── DIMENSIONS ──────────────────────────

CREATE TABLE IF NOT EXISTS dim_fund (
    fund_id            INTEGER PRIMARY KEY,
    amfi_code          INTEGER NOT NULL UNIQUE,
    fund_house         TEXT    NOT NULL,
    scheme_name        TEXT    NOT NULL,
    category           TEXT,                   -- Equity / Debt / Hybrid
    sub_category       TEXT,                   -- Large Cap / Mid Cap / ELSS …
    plan               TEXT,                   -- Regular / Direct
    benchmark          TEXT,
    expense_ratio_pct  REAL    CHECK (expense_ratio_pct > 0),
    fund_manager       TEXT,
    risk_category      TEXT,
    sebi_category_code TEXT,
    launch_date        TEXT                    -- ISO-8601 YYYY-MM-DD
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id     INTEGER PRIMARY KEY,
    date        TEXT    NOT NULL UNIQUE,        -- ISO-8601 YYYY-MM-DD
    year        INTEGER NOT NULL,
    quarter     INTEGER NOT NULL,               -- 1–4
    month       INTEGER NOT NULL,               -- 1–12
    month_name  TEXT,
    week        INTEGER,
    day_of_week TEXT,
    is_weekday  INTEGER                         -- 1 = Mon–Fri
);

-- ───────────────────────── FACTS ──────────────────────────────

CREATE TABLE IF NOT EXISTS fact_nav (
    nav_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_id  INTEGER NOT NULL REFERENCES dim_fund(fund_id),
    date_id  INTEGER NOT NULL REFERENCES dim_date(date_id),
    nav      REAL    NOT NULL CHECK (nav > 0),
    UNIQUE (fund_id, date_id)
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    tx_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id        TEXT    NOT NULL,
    fund_id            INTEGER NOT NULL REFERENCES dim_fund(fund_id),
    date_id            INTEGER NOT NULL REFERENCES dim_date(date_id),
    transaction_type   TEXT    NOT NULL CHECK (transaction_type IN ('Sip','Lumpsum','Redemption')),
    amount_inr         REAL    NOT NULL CHECK (amount_inr > 0),
    state              TEXT,
    city               TEXT,
    city_tier          TEXT,                   -- T30 / B30
    age_group          TEXT,
    gender             TEXT,
    annual_income_lakh REAL,
    payment_mode       TEXT,
    kyc_status         TEXT    CHECK (kyc_status IN ('Verified','Pending'))
);

CREATE TABLE IF NOT EXISTS fact_performance (
    perf_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_id              INTEGER NOT NULL REFERENCES dim_fund(fund_id),
    return_1yr_pct       REAL,
    return_3yr_pct       REAL,
    return_5yr_pct       REAL,
    benchmark_3yr_pct    REAL,
    alpha                REAL,
    beta                 REAL,
    sharpe_ratio         REAL,
    sortino_ratio        REAL,
    std_dev_ann_pct      REAL,
    max_drawdown_pct     REAL,
    aum_crore            REAL    CHECK (aum_crore > 0),
    expense_ratio_pct    REAL    CHECK (expense_ratio_pct BETWEEN 0.1 AND 2.5),
    morningstar_rating   INTEGER CHECK (morningstar_rating BETWEEN 1 AND 5),
    risk_grade           TEXT,
    return_1yr_flag      INTEGER DEFAULT 0,
    expense_ratio_flag   INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS fact_portfolio_holdings (
    holding_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_id           INTEGER NOT NULL REFERENCES dim_fund(fund_id),
    stock_symbol      TEXT    NOT NULL,
    stock_name        TEXT,
    sector            TEXT,
    weight_pct        REAL    CHECK (weight_pct > 0),
    market_value_cr   REAL,
    current_price_inr REAL,
    portfolio_date    TEXT                     -- ISO-8601 YYYY-MM-DD
);

CREATE TABLE IF NOT EXISTS fact_benchmark (
    bench_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    date_id     INTEGER NOT NULL REFERENCES dim_date(date_id),
    index_name  TEXT    NOT NULL,
    close_value REAL    NOT NULL CHECK (close_value > 0),
    UNIQUE (date_id, index_name)
);

CREATE TABLE IF NOT EXISTS fact_aum_by_fund_house (
    aum_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    date             TEXT    NOT NULL,
    fund_house        TEXT    NOT NULL,
    aum_lakh_crore   REAL,
    aum_crore        REAL    CHECK (aum_crore > 0),
    num_schemes      INTEGER,
    UNIQUE (date, fund_house)
);

CREATE TABLE IF NOT EXISTS fact_sip_inflows (
    sip_id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    month                     TEXT NOT NULL UNIQUE,
    sip_inflow_crore          REAL NOT NULL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh     REAL,
    sip_aum_lakh_crore        REAL,
    yoy_growth_pct            REAL             -- NULL for first 12 months
);

CREATE TABLE IF NOT EXISTS fact_category_inflows (
    ci_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    month            TEXT    NOT NULL,
    category         TEXT    NOT NULL,
    net_inflow_crore REAL,
    UNIQUE (month, category)
);

CREATE TABLE IF NOT EXISTS fact_folio_count (
    folio_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    month                 TEXT    NOT NULL UNIQUE,
    total_folios_crore    REAL,
    equity_folios_crore   REAL,
    debt_folios_crore     REAL,
    hybrid_folios_crore   REAL,
    others_folios_crore   REAL
);

-- ───────────────────────── INDEXES ────────────────────────────
CREATE INDEX IF NOT EXISTS idx_nav_fund    ON fact_nav(fund_id);
CREATE INDEX IF NOT EXISTS idx_nav_date    ON fact_nav(date_id);
CREATE INDEX IF NOT EXISTS idx_tx_fund     ON fact_transactions(fund_id);
CREATE INDEX IF NOT EXISTS idx_tx_date     ON fact_transactions(date_id);
CREATE INDEX IF NOT EXISTS idx_tx_investor ON fact_transactions(investor_id);
CREATE INDEX IF NOT EXISTS idx_tx_type     ON fact_transactions(transaction_type);
CREATE INDEX IF NOT EXISTS idx_tx_state    ON fact_transactions(state);
CREATE INDEX IF NOT EXISTS idx_ph_fund     ON fact_portfolio_holdings(fund_id);
CREATE INDEX IF NOT EXISTS idx_bi_date     ON fact_benchmark(date_id);
CREATE INDEX IF NOT EXISTS idx_bi_name     ON fact_benchmark(index_name);
CREATE INDEX IF NOT EXISTS idx_perf_fund   ON fact_performance(fund_id);
