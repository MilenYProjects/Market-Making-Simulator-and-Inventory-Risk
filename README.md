# Market Making Simulator & Inventory Risk Engine

A Python-based market-making simulation investigating the relationship between spread capture, liquidity provision, inventory exposure and trading profitability under varying market conditions.

**1,800 Simulations | 6 Market Scenarios | 3 Quoting Strategies | 9 Million Simulated Strategy-Events**

![Trading Performance Dashboard](01_Trading_Performance.png)

## Research Objective

Investigate how market-making strategies respond to changing market conditions and evaluate whether dynamic quoting and inventory-aware pricing improve trading performance and downside risk management.

The framework focuses on understanding the trade-off between generating execution revenue and maintaining controlled directional exposure.

## Market Making Strategies

| Strategy | Quoting Methodology |
|---|---|
| Fixed Spread | Maintains a constant bid-ask spread |
| Adaptive Spread | Adjusts bid-ask spreads according to market volatility |
| Inventory-Aware | Incorporates volatility-adjusted spreads and inventory-dependent quote skew |

## Market Microstructure & Dynamic Quoting

![Dynamic Quoting Analysis](05_Quoting_Analysis.png)

The simulation incorporates:

- Stochastic mid-price movements
- Dynamic bid-ask pricing
- Probabilistic order execution
- Inventory-dependent quote adjustments
- Position limits
- Transaction costs
- Terminal inventory liquidation costs

When inventory becomes excessively long or short, the inventory-aware strategy adjusts its quotes to encourage offsetting transactions and reduce directional exposure.

## Market Stress Testing

Each strategy is evaluated across six market conditions:

| Market Scenario | Risk Investigated |
|---|---|
| Normal Market | Baseline strategy performance |
| Liquidity Shortage | Reduced execution opportunities |
| Extreme Volatility | Increased price uncertainty and sudden price shocks |
| One-Sided Buying Pressure | Short inventory accumulation |
| One-Sided Selling Pressure | Long inventory accumulation |
| Combined Market Stress | Simultaneous liquidity, volatility and order-flow risks |

![Market Stress Testing](02_Stress_Test.png)

## Monte Carlo Analysis

Each strategy-scenario combination is evaluated using 100 Monte Carlo trials, producing 1,800 simulations across 9 million strategy-events.

Common price paths and random execution draws are used across competing strategies within each trial to improve comparability.

![Monte Carlo Performance](03_Monte_Carlo.png)

Performance is evaluated using:

- Mean and median net P&L
- Maximum drawdown
- Average absolute inventory
- Execution frequency
- Percentage of losing simulations
- P&L distribution percentiles
- Execution and inventory P&L attribution

## Strategy Performance Analysis

![Strategy Performance Heatmap](04_Performance_Heatmap.png)

### Extreme Volatility Results

| Performance Metric | Fixed Spread | Adaptive Spread | Inventory-Aware |
|---|---:|---:|---:|
| Mean Net P&L | £50.40 | £149.61 | £131.99 |
| Mean Maximum Drawdown | £786.52 | £427.67 | £118.76 |
| Losing Simulations | 47% | 27% | 12% |

### Key Findings

**Inventory Risk Management**

Under normal market conditions, inventory-aware quoting reduced mean maximum drawdown by approximately 90% and average absolute inventory exposure by 83% relative to fixed-spread quoting.

**Volatility Adaptation**

During extreme volatility, adaptive-spread quoting generated the highest average net P&L, while inventory-aware pricing provided stronger downside protection.

**Liquidity Risk**

Reduced order arrival intensity substantially weakened profitability across all strategies, illustrating the dependence of market-making revenue on execution frequency.

**Order Flow Imbalance**

Persistent buying or selling pressure generated substantial directional inventory exposure. Inventory-aware quoting mitigated this accumulation by adjusting bid and ask prices.

**Combined Market Stress**

All three strategies generated negative average net P&L under combined market stress. However, inventory-aware quoting reduced mean maximum drawdown by approximately 70% relative to fixed-spread quoting.

## Risk Management & P&L Attribution

The framework separates trading performance into execution-related and inventory-related P&L.

This distinction helps identify whether profitability originates from liquidity provision or exposure to underlying market price movements.

Risk management mechanisms include:

- Hard inventory limits
- Inventory-dependent quote skew
- Volatility-adjusted spreads
- Transaction fees
- Mark-to-market valuation
- Estimated terminal inventory liquidation costs

## Data & Critical Model Limitations

The framework uses reproducible synthetic market data rather than historical exchange observations.

Price movements, order arrival probabilities and execution behaviour are generated using illustrative stochastic assumptions.

Key limitations include:

- No explicit limit order book or queue positioning
- No execution latency or market impact
- No informed order flow or adverse selection
- Uncalibrated execution probability and quoting parameters
- Direct knowledge of simulated volatility rather than real-time volatility estimation
- Simplified terminal inventory liquidation assumptions
- Independent modelling of underlying price shocks and order-flow imbalance

The findings demonstrate comparative strategy behaviour within a controlled simulation environment and should not be interpreted as evidence of real-world trading profitability.

## Future Development

- Historical limit order book validation
- Adverse selection modelling
- Parameter sensitivity analysis
- Rolling volatility estimation
- Execution latency modelling
- More realistic liquidity and market impact assumptions

## Technical Stack

- Python
- NumPy
- Pandas
- Matplotlib

## Running the Simulation

Install dependencies:

```bash
pip install numpy pandas matplotlib
```

Execute the Python script:

```bash
python Market_Making_Engine.py
```

The engine automatically generates trading dashboards, stress-testing visualisations, Monte Carlo distributions and CSV performance analysis files.

## Conclusion

The simulation highlights the importance of balancing execution profitability with inventory risk and downside protection.

While wider spreads may improve execution edge, profitability also depends on order arrival rates, market volatility and the ability to manage unwanted directional exposure.

The results demonstrate that maximising absolute P&L alone is insufficient when evaluating market-making strategy robustness.
