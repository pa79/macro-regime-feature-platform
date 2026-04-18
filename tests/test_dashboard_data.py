from pathlib import Path

from data_access import load_dashboard_data


def test_dashboard_data_loader_uses_example_csv(tmp_path: Path) -> None:
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "macro_market_features_demo.csv").write_text(
        "date,cpi_yoy_pct,unemployment_rate,term_spread,spy_close,qqq_close,spy_vol_21d,qqq_vol_21d,spy_drawdown,qqq_drawdown,macro_regime\n"
        "2024-01-01,3.0,4.0,1.0,500,400,0.1,0.2,-0.03,-0.04,Mixed Regime\n"
    )
    frame = load_dashboard_data(tmp_path)
    assert len(frame) == 1
    assert frame.loc[0, "macro_regime"] == "Mixed Regime"

