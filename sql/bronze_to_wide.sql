SELECT
    date,
    MAX(CASE WHEN series_id = 'FEDFUNDS' THEN value END) AS fed_funds,
    MAX(CASE WHEN series_id = 'CPIAUCSL' THEN value END) AS cpi_index,
    MAX(CASE WHEN series_id = 'UNRATE' THEN value END) AS unemployment_rate,
    MAX(CASE WHEN series_id = 'GS10' THEN value END) AS treasury_10y,
    MAX(CASE WHEN series_id = 'TB3MS' THEN value END) AS treasury_3m,
    MAX(CASE WHEN series_id = 'BAA' THEN value END) AS baa_yield,
    MAX(CASE WHEN series_id = 'SPY_CLOSE' THEN value END) AS spy_close,
    MAX(CASE WHEN series_id = 'QQQ_CLOSE' THEN value END) AS qqq_close
FROM silver_market_observations
GROUP BY 1
ORDER BY 1

