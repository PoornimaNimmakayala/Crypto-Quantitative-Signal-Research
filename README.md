# Cryptocurrency Quantitative Signal Research

Independent, AI-assisted reconstruction of general momentum and mean-reversion research concepts, December 2026. This is not employer research, proprietary code, or a reproduction of an earlier claimed performance improvement.

## Methodology

Daily BTC-USD and ETH-USD adjusted closes from Yahoo Finance (via yfinance), 2018–2025. Six fixed long/cash signals: 20- and 60-day momentum, 10/50-day moving average crossover, three-day reversal, 20-day z-score below -1, and 14-day simple-average RSI below 30. Each asset has a maximum 50% portfolio allocation; uninvested capital earns zero. The ensemble averages all six allocations. Passive benchmark targets 50% BTC and 50% ETH daily. Signals use only information available at close t; execution is assumed at the next close, with subsequent close-to-close returns. Daily turnover accounts for drift from previous target weights. Costs of 0, 10 and 25 basis points per traded notional are evaluated, including entry but not terminal liquidation. No leverage or shorting.

Development period 2019–2021; evaluation 2022–2025. Rules are fixed, not fitted; evaluation is retrospective, not a live track record. The two assets were selected with hindsight; results are subject to selection bias, assumed execution, omitted taxes and custody costs, and zero cash yield. Lower drawdown can reflect lower market exposure, not superior skill. Sharpe uses zero risk-free rate and 365-day annualisation. No statistical significance claim is made.

## Run

```bash
pip install -r requirements.txt
python analysis.py
```

`python analysis.py --smoke-test` runs synthetic data in a separate directory. Real results are not included until the data run succeeds. Outputs: `metrics.csv`, `evaluation.csv`, `equity_curves.png`, `drawdowns.png` in `results/`. No raw market data redistributed; consult provider terms before sharing.
