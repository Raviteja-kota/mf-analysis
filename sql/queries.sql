-- =============================================================
--  Bluestock Mutual Fund Analytics — 10 Analytical Queries
--  File   : queries.sql
--  DB     : bluestock_mf.db  (SQLite)
--  Date   : 2026-06-03
-- =============================================================

-- ─────────────────────────────────────────────────────────────
-- Q1. Top 5 funds by AUM (from scheme_performance snapshot)
-- ─────────────────────────────────────────────────────────────
SELECT
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    p.aum_crore,
    p.expense_ratio_pct,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.fund_id = f.fund_id
ORDER BY p.aum_crore DESC
LIMIT 5;

-- ─────────────────────────────────────────────────────────────
-- Q2. Average NAV per month for each fund (2024)
-- ─────────────────────────────────────────────────────────────
SELECT
    f.scheme_name,
    d.year,
    d.month,
    d.month_name,
    ROUND(AVG(n.nav), 4)  AS avg_nav,
    ROUND(MIN(n.nav), 4)  AS min_nav,
    ROUND(MAX(n.nav), 4)  AS max_nav
FROM fact_nav n
JOIN dim_fund f ON n.fund_id = f.fund_id
JOIN dim_date d ON n.date_id = d.date_id
WHERE d.year = 2024
GROUP BY f.fund_id, d.year, d.month
ORDER BY f.scheme_name, d.month;

-- ─────────────────────────────────────────────────────────────
-- Q3. SIP Year-over-Year growth (inflow + account count)
-- ─────────────────────────────────────────────────────────────
SELECT
    strftime('%Y', month) AS year,
    SUM(sip_inflow_crore)           AS total_sip_inflow_crore,
    AVG(active_sip_accounts_crore)  AS avg_active_accounts_crore,
    SUM(new_sip_accounts_lakh)      AS total_new_accounts_lakh,
    ROUND(AVG(yoy_growth_pct), 2)   AS avg_yoy_growth_pct
FROM fact_sip_inflows
GROUP BY year
ORDER BY year;

-- ─────────────────────────────────────────────────────────────
-- Q4. Transaction volume and investor count by state
-- ─────────────────────────────────────────────────────────────
SELECT
    t.state,
    COUNT(*)                          AS total_transactions,
    ROUND(SUM(t.amount_inr)/1e7, 2)   AS total_amount_crore,
    ROUND(AVG(t.amount_inr), 0)        AS avg_amount_inr,
    COUNT(DISTINCT t.investor_id)      AS unique_investors,
    SUM(CASE WHEN t.transaction_type = 'Sip'        THEN 1 ELSE 0 END) AS sip_count,
    SUM(CASE WHEN t.transaction_type = 'Lumpsum'    THEN 1 ELSE 0 END) AS lumpsum_count,
    SUM(CASE WHEN t.transaction_type = 'Redemption' THEN 1 ELSE 0 END) AS redemption_count
FROM fact_transactions t
GROUP BY t.state
ORDER BY total_amount_crore DESC;

-- ─────────────────────────────────────────────────────────────
-- Q5. Funds with expense_ratio < 1% and their performance
-- ─────────────────────────────────────────────────────────────
SELECT
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    f.plan,
    p.expense_ratio_pct,
    p.return_1yr_pct,
    p.return_3yr_pct,
    p.sharpe_ratio,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.fund_id = f.fund_id
WHERE p.expense_ratio_pct < 1.0
ORDER BY p.expense_ratio_pct ASC;

-- ─────────────────────────────────────────────────────────────
-- Q6. Monthly category-wise net inflow trend (2024)
-- ─────────────────────────────────────────────────────────────
SELECT
    month,
    category,
    net_inflow_crore,
    ROUND(net_inflow_crore - LAG(net_inflow_crore) OVER
          (PARTITION BY category ORDER BY month), 2) AS mom_change_crore
FROM fact_category_inflows
WHERE month >= '2024-01'
ORDER BY month, category;

-- ─────────────────────────────────────────────────────────────
-- Q7. Best alpha generators — Direct vs Regular plan comparison
-- ─────────────────────────────────────────────────────────────
SELECT
    f.fund_house,
    f.sub_category,
    MAX(CASE WHEN f.plan = 'Direct'  THEN p.return_1yr_pct END) AS direct_1yr_return,
    MAX(CASE WHEN f.plan = 'Regular' THEN p.return_1yr_pct END) AS regular_1yr_return,
    ROUND(MAX(CASE WHEN f.plan = 'Direct'  THEN p.return_1yr_pct END) -
          MAX(CASE WHEN f.plan = 'Regular' THEN p.return_1yr_pct END), 2)  AS direct_alpha,
    MAX(CASE WHEN f.plan = 'Direct'  THEN p.expense_ratio_pct END) AS direct_er,
    MAX(CASE WHEN f.plan = 'Regular' THEN p.expense_ratio_pct END) AS regular_er
FROM fact_performance p
JOIN dim_fund f ON p.fund_id = f.fund_id
GROUP BY f.fund_house, f.sub_category
HAVING direct_1yr_return IS NOT NULL AND regular_1yr_return IS NOT NULL
ORDER BY direct_alpha DESC;

-- ─────────────────────────────────────────────────────────────
-- Q8. Top 10 most held stocks across all fund portfolios
-- ─────────────────────────────────────────────────────────────
SELECT
    ph.stock_symbol,
    ph.stock_name,
    ph.sector,
    COUNT(DISTINCT ph.fund_id)              AS funds_holding,
    ROUND(AVG(ph.weight_pct), 2)            AS avg_weight_pct,
    ROUND(SUM(ph.market_value_cr), 2)       AS total_market_value_cr
FROM fact_portfolio_holdings ph
GROUP BY ph.stock_symbol
ORDER BY funds_holding DESC, total_market_value_cr DESC
LIMIT 10;

-- ─────────────────────────────────────────────────────────────
-- Q9. NAV vs Benchmark index — fund performance tracking (2024)
--     Using NIFTY50 as market proxy for Equity funds
-- ─────────────────────────────────────────────────────────────
WITH nav_2024 AS (
    SELECT
        n.fund_id,
        MIN(CASE WHEN d.date = '2024-01-02' THEN n.nav END) AS nav_start,
        MAX(CASE WHEN d.date = '2024-12-31' THEN n.nav END) AS nav_end
    FROM fact_nav n
    JOIN dim_date d ON n.date_id = d.date_id
    WHERE d.year = 2024
    GROUP BY n.fund_id
),
bench_2024 AS (
    SELECT
        MIN(CASE WHEN d.date = '2024-01-02' THEN b.close_value END) AS bench_start,
        MAX(CASE WHEN d.date = '2024-12-31' THEN b.close_value END) AS bench_end
    FROM fact_benchmark b
    JOIN dim_date d ON b.date_id = d.date_id
    WHERE b.index_name = 'NIFTY50' AND d.year = 2024
)
SELECT
    f.scheme_name,
    f.sub_category,
    ROUND(100.0 * (n.nav_end - n.nav_start) / n.nav_start, 2)         AS fund_return_2024_pct,
    ROUND(100.0 * (bx.bench_end - bx.bench_start) / bx.bench_start, 2) AS nifty50_return_2024_pct,
    ROUND(100.0 * (n.nav_end - n.nav_start) / n.nav_start -
          100.0 * (bx.bench_end - bx.bench_start) / bx.bench_start, 2) AS excess_return_pct
FROM nav_2024 n
JOIN dim_fund f ON n.fund_id = f.fund_id
CROSS JOIN bench_2024 bx
WHERE n.nav_start IS NOT NULL AND n.nav_end IS NOT NULL
  AND f.category = 'Equity'
ORDER BY excess_return_pct DESC;

-- ─────────────────────────────────────────────────────────────
-- Q10. Investor demographic breakdown — T30 vs B30 cities
--      by age group, gender, and transaction type
-- ─────────────────────────────────────────────────────────────
SELECT
    t.city_tier,
    t.age_group,
    t.gender,
    t.transaction_type,
    COUNT(*)                           AS tx_count,
    ROUND(SUM(t.amount_inr)/1e7, 2)   AS total_crore,
    ROUND(AVG(t.amount_inr), 0)        AS avg_ticket_size,
    ROUND(100.0 * COUNT(*) /
          SUM(COUNT(*)) OVER (PARTITION BY t.city_tier), 2) AS pct_within_tier
FROM fact_transactions t
GROUP BY t.city_tier, t.age_group, t.gender, t.transaction_type
ORDER BY t.city_tier, total_crore DESC;
