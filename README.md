# Market Making Simulator & Inventory Risk Engine

A Python-based trading simulation investigating the trade-off between profitability, liquidity provision and inventory risk across different market conditions.

**1,800 simulations | 6 market scenarios | 3 quoting strategies | 9 million simulated strategy-events**

## Project Objective

Evaluate how market-making strategies respond to changes in volatility, liquidity and order flow, with particular emphasis on inventory exposure and downside risk.

## Trading Strategies

| Strategy | Methodology |
|---|---|
| Fixed Spread | Maintains a constant bid-ask spread |
| Adaptive Spread | Adjusts quoted spreads according to market volatility |
| Inventory-Aware | Dynamically adjusts spreads and quote positioning to manage inventory exposure |

## Market Stress Testing

- Normal market conditions
- Liquidity shortages
- Extreme volatility
- One-sided buying pressure
- One-sided selling pressure
- Combined market stress

Each strategy is evaluated against 100 Monte Carlo trials per market scenario.

## Key Findings

- Inventory-aware quoting reduced average maximum drawdown by approximately 90% under normal market conditions compared with fixed-spread quoting.
- During extreme volatility, adaptive spreads generated the highest average net P&L, while inventory-aware quoting provided stronger downside protection.
- Persistent one-sided order flow resulted in substantial inventory accumulation for non-inventory-aware strategies.
- Under combined market stress, all three strategies generated negative average returns, highlighting the limitations of spread capture during adverse conditions.

## Performance Under Extreme Volatility

| Metric | Fixed Spread | Adaptive Spread | Inventory-Aware |
|---|---:|---:|---:|
| Mean Net P&L | £50.40 | £149.61 | £131.99 |
| Mean Maximum Drawdown | £786.52 | £427.67 | £118.76 |
| Losing Simulations | 47% | 27% | 12% |

## Risk Management Framework

- Dynamic bid-ask quoting
- Inventory limits and quote skew
- Transaction costs
- Mark-to-market P&L
- Execution and inventory P&L decomposition
- Terminal inventory liquidation costs
- Monte Carlo analysis and downside risk evaluation

## Data & Model Limitations

The simulation uses reproducible synthetic market data generated through stochastic price movements and probabilistic order execution.

Model assumptions are illustrative rather than empirically calibrated. The framework does not explicitly incorporate limit order book queue positioning, execution latency, market impact or adverse selection.

Results demonstrate comparative strategy behaviour under controlled conditions rather than proven real-world trading profitability.

## Technical Stack

Python | NumPy | Pandas | Matplotlib

## Running the Simulation

Install the required dependencies:

```bash
pip install numpy pandas matplotlib
```

Execute the simulation:

```bash
python Market_Making_Engine.py
```

The engine automatically generates performance dashboards, stress-testing visualisations, Monte Carlo distributions and CSV analysis files.

## Conclusion

The results highlight the importance of balancing spread capture with inventory risk management. Maximising trading profitability alone is insufficient when market conditions introduce substantial directional exposure and execution uncertainty.
