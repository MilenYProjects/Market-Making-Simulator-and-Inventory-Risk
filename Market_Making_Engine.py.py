"""Synthetic market-making research, not a live trading backtest.

Run: python Market_Making_Engine.py
Dependencies: numpy, pandas, matplotlib
All parameters are illustrative, not calibrated to exchange data.
"""
# SECTION 01 — IMPORTS AND CONFIGURATION
# pathlib builds Windows-compatible output paths.
# math handles scalar exponential calculations inside the execution loop.
from pathlib import Path
import math
import argparse
import sys
import numpy as np
import pandas as pd
import matplotlib
# Use a reliable non-interactive backend by default. This avoids PyCharm's
# optional scientific plotting backend; the PNGs are still saved in full.

import matplotlib.pyplot as plt

# N is the number of simulated market events in each trial, not seconds.
# RUNS controls the number of independent trials per scenario.
# SEED makes the experiment reproducible.
N = 5000
RUNS = 100
SEED = 42
# Hard position limit in shares and illustrative fee per executed share (£).
LIMIT = 100
FEE = .005
OUTPUT = Path(__file__).resolve().parent / "market_making_results_v2"
STRATEGIES = ["Fixed spread", "Adaptive spread", "Inventory-aware"]
# Per-event price volatility (£), order intensity multiplier, customer buy bias, jump (£)
SCENARIOS = {
    "Normal": (.05, 1., 0., 0.),
    "Liquidity shortage": (.05, .20, 0., 0.),
    "Extreme volatility": (.35, 1., 0., -2.),
    "Buying pressure": (.10, 1., .65, 0.),
    "Selling pressure": (.10, 1., -.65, 0.),
    "Combined stress": (.35, .20, -.65, -2.),
}
COLORS = ["#8ca5ff", "#e6ad59", "#40dbc2"]
BG, PANEL, TEXT, MUTED = "#0d1422", "#131e30", "#e5eaf5", "#9aaac0"

# SECTION 02 — SYNTHETIC MARKET DATA
# No exchange API or historical prices are used. Each scenario defines an
# assumed price volatility, order intensity, customer buying bias and jump.
def market_path(scenario, seed):
    """Generate a reproducible synthetic price path and execution draws."""
    vol, liquidity, bias, jump = SCENARIOS[scenario]
    rng = np.random.default_rng(seed)
    # Independent price and execution random draws; common across strategies.
    shocks = rng.normal(0, vol, N)
    shocks[N//2] += jump
    mid = np.maximum(1., 100 + np.cumsum(shocks))
    draws = rng.random((N, 2))
    return mid, draws, vol, liquidity, bias

# SECTION 03 — MARKET-MAKING ENGINE
# Convert prices into bid/ask quotes, simulate fills and update risk.
def simulate(path, strategy, trace=False):
    """Run one strategy against a shared price path and random fill draws."""
    mid, draws, vol, liquidity, bias = path
    # Fixed spread: always quote £0.10 wide.
    # Adaptive/inventory-aware spreads: increase with assumed volatility.
    half = .05 if strategy == 0 else .03 + .5 * vol
    cash, q, peak, max_dd, abs_sum, max_q = 0., 0, 0., 0., 0., 0
    executions = 0
    execution_pnl = inventory_pnl = 0.
    log = []
    prev = mid[0]
    # Each iteration represents a new quoting opportunity.
    for t, (price, (u, w)) in enumerate(zip(mid.tolist(), draws.tolist())):
        # Existing inventory gains or loses value when the mid-price moves.
        inventory_pnl += q * (price-prev)
        prev = price
        # Inventory skew shifts both quotes DOWN when long and UP when short.
        # This encourages trades that bring the position back toward zero.
        skew = q*.002 if strategy == 2 else 0.
        bid, ask = price-half-skew, price+half-skew
        # Customer buying pressure generates maker sells, and vice versa.
        # This is a stylised fill model, not a matching engine.
        pb = min(1., .35*liquidity*(1-bias)*math.exp(-8*(price-bid)))
        ps = min(1., .35*liquidity*(1+bias)*math.exp(-8*(ask-price)))
        # Bernoulli trials: compare each random draw to its fill probability.
        # The customer buys at our ask; the market maker sells.
        # The customer sells at our bid; the market maker buys.
        buy = int(u < pb and q < LIMIT)
        # Both risk limits use the pre-event inventory.
        sell = int(w < ps and q > -LIMIT)
        # Update shares and cash; fees apply to BOTH sides.
        q += buy-sell
        cash += sell*(ask-FEE)-buy*(bid+FEE)
        # Execution contribution is the signed edge relative to current mid,
        # net of fees. It is NOT necessarily realised round-trip profit.
        execution_pnl += buy*(price-bid-FEE)+sell*(ask-price-FEE)
        executions += buy+sell
        # Mark-to-market equity: cash plus the value of remaining shares.
        pnl = cash+q*price
        # Drawdown measures the decline from the highest equity seen so far.
        peak = max(peak,pnl)
        dd = peak-pnl
        max_dd = max(max_dd,dd)
        abs_sum += abs(q)
        max_q = max(max_q,abs(q))
        if trace:
            log.append((t,price,bid,ask,ask-bid,q,cash,pnl,dd,buy,sell,execution_pnl,inventory_pnl))
    # Terminal liquidation at assumed half spread plus per-share fee.
    liquidation_cost = abs(q)*(half+FEE)
    # Accounting check: marked P&L must equal execution + inventory P&L.
    # Risk check: no simulated position may exceed the inventory cap.
    assert abs(pnl-execution_pnl-inventory_pnl) < 1e-7
    assert max_q <= LIMIT
    metrics = dict(pnl=pnl, net_pnl=pnl-liquidation_cost, max_drawdown=max_dd,
                   avg_abs_inventory=abs_sum/N, max_inventory=max_q,
                   executions=executions, final_inventory=q,
                   execution_pnl=execution_pnl, inventory_pnl=inventory_pnl,
                   liquidation_cost=liquidation_cost)
    if trace:
        return metrics, pd.DataFrame(log,columns=["event","mid","bid","ask","spread","inventory","cash","pnl","drawdown","buy","sell","execution_pnl","inventory_pnl"])
    return metrics

# SECTION 04 — VISUAL DESIGN HELPERS
# Centralised colours and axis styling keep every chart consistent.
def style(ax):
    ax.set_facecolor(PANEL)
    ax.grid(alpha=.13,color=MUTED)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)

def figure(title, subtitle, shape=(2,2), size=(15,9)):
    fig, axes = plt.subplots(*shape,figsize=size,facecolor=BG,squeeze=False)
    fig.subplots_adjust(left=.09,right=.96,bottom=.12,top=.78,hspace=.43,wspace=.30)
    fig.text(.09,.96,"MARKET MICROSTRUCTURE / STRATEGY LAB",color=COLORS[2],weight="bold",fontsize=11)
    fig.text(.09,.90,title,weight="bold",fontsize=23)
    fig.text(.09,.85,subtitle,color=MUTED,fontsize=10)
    for ax in axes.flat:
        style(ax)
    fig.text(.96,.035,"Synthetic data • Illustrative assumptions • Not live trading results",ha="right",color=MUTED,fontsize=9)
    return fig,axes

def save(fig,name):
    fig.savefig(OUTPUT/name,dpi=180,facecolor=BG)
    return fig

# SECTION 05 — REPORTING AND VISUALISATION
# Representative traces show how the strategies behave over time;
# Monte Carlo aggregates describe behaviour across many random paths.
def dashboards(traces, summary, runs):
    plt.rcParams.update({"font.family":"DejaVu Sans","text.color":TEXT,"axes.labelcolor":MUTED,
                         "axes.titlecolor":TEXT,"xtick.color":MUTED,"ytick.color":MUTED})
    # Dashboard 1: time-series comparison for one normal-market trial.
    fig, axes = figure("Trading performance & inventory risk","Normal market | Representative seed 42 | Before terminal liquidation")
    for ax, col, title, ylabel in zip(axes.flat,["pnl","inventory","drawdown","spread"],
            ["01  Cumulative P&L","02  Net inventory","03  Drawdown","04  Quoted spread"],
            ["P&L (£)","Shares","Drawdown (£)","Spread (£)"]):
        for i,name in enumerate(STRATEGIES):
            d=traces[("Normal",name)]
            ax.plot(d.event,-d[col] if col=="drawdown" else d[col],color=COLORS[i],lw=1.2,label=name)
        ax.set(title=title,xlabel="Event",ylabel=ylabel)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc="lower left",bbox_to_anchor=(.08,.035),ncol=3,frameon=False,labelcolor=TEXT)
    save(fig,"01_Trading_Performance.png")

    # Dashboard 2: compare averages across all six stress scenarios.
    fig,axes=figure("Market stress testing","Mean outcomes across all Monte Carlo trials")
    x=np.arange(len(SCENARIOS)); width=.24
    for ax,col,title,ylabel in zip(axes.flat,["mean_net_pnl","mean_drawdown","mean_inventory","mean_executions"],
        ["01  Net P&L after liquidation","02  Maximum drawdown","03  Absolute inventory","04  Execution count"],
        ["P&L (£)","Drawdown (£)","Shares","Fills"]):
        for i,name in enumerate(STRATEGIES):
            d=summary[summary.strategy==name].set_index("scenario").reindex(SCENARIOS)
            ax.bar(x+(i-1)*width,d[col],width,color=COLORS[i],label=name)
        ax.set_xticks(x)
        ax.set_xticklabels(["Normal","Low liq.","High vol.","Buy bias","Sell bias","Combined"],rotation=20,ha="right")
        ax.set(title=title,ylabel=ylabel)
        ax.axhline(0,color=MUTED,lw=.7)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc="lower left",bbox_to_anchor=(.08,.035),ncol=3,frameon=False,labelcolor=TEXT)
    save(fig,"02_Stress_Test.png")

    # Dashboard 3: distribution, median, quartiles and outlying outcomes.
    fig,axes=figure("Monte Carlo robustness","Net P&L distributions across independent trials",shape=(2,3),size=(16,10))
    for ax,scenario in zip(axes.flat,SCENARIOS):
        samples=[runs[(runs.scenario==scenario)&(runs.strategy==s)].net_pnl for s in STRATEGIES]
        bp=ax.boxplot(samples,patch_artist=True,showfliers=True)
        for box,c in zip(bp["boxes"],COLORS):
            box.set_facecolor(c);box.set_alpha(.7)
        for med in bp["medians"]:med.set_color("white")
        ax.set_xticks([1,2,3])
        ax.set_xticklabels(["Fixed","Adaptive","Inventory"])
        ax.set_title(scenario,loc="left",weight="bold")
        ax.set_ylabel("Net P&L (£)")
        ax.axhline(0,color=MUTED,ls="--",lw=.8)
    save(fig,"03_Monte_Carlo.png")

    # Dashboard 4: compact matrix of profitability and inventory risk.
    fig,axes=figure("Strategy comparison matrix","Net P&L and inventory risk | Monte Carlo averages",shape=(1,2),size=(15,7))
    for ax,col,title,cmap in zip(axes.flat,["mean_net_pnl","mean_inventory"],["Mean net P&L (£)","Mean absolute inventory (shares)"],["RdYlGn","Blues_r"]):
        a=summary.pivot(index="scenario",columns="strategy",values=col).reindex(index=SCENARIOS,columns=STRATEGIES).to_numpy()
        kwargs={"vmin":-max(abs(a).max(),1),"vmax":max(abs(a).max(),1)} if col=="mean_net_pnl" else {}
        im=ax.imshow(a,cmap=cmap,aspect="auto",**kwargs)
        ax.set_xticks(range(3))
        ax.set_xticklabels(["Fixed","Adaptive","Inventory"])
        ax.set_yticks(range(6))
        ax.set_yticklabels(list(SCENARIOS))
        ax.set_title(title)
        ax.grid(False)
        for r in range(6):
            for c in range(3):
                rgba=im.cmap(im.norm(a[r,c]))
                luminance=.299*rgba[0]+.587*rgba[1]+.114*rgba[2]
                ax.text(c,r,f"{a[r,c]:.1f}",ha="center",va="center",color="#101820" if luminance>.55 else "white",weight="bold")
    fig.subplots_adjust(left=.16,wspace=.52)
    save(fig,"04_Performance_Heatmap.png")

    # Dashboard 5: zoom into quoting behaviour around a synthetic shock.
    fig,axes=figure("Market structure & quoting","Representative combined stress trial | Mid-price and market-maker quotes",shape=(2,1))
    d=traces[("Combined stress","Inventory-aware")]
    for col,c in [("mid",TEXT),("bid",COLORS[2]),("ask",COLORS[1])]:
        axes[0,0].plot(d.event,d[col],color=c,lw=1,label=col)
    axes[0,0].set(title="01  Mid-price and quotes",ylabel="Price (£)")
    axes[0,0].legend(facecolor=PANEL,labelcolor=TEXT)
    # Zoom to reveal actual bid and ask separation.
    for col,c in [("mid",TEXT),("bid",COLORS[2]),("ask",COLORS[1])]:
        z=d.iloc[N//2-35:N//2+35]
        axes[1,0].plot(z.event,z[col],color=c,lw=1.4,label=col)
    axes[1,0].set(title="02  Quote behaviour around price shock",ylabel="Price (£)",xlabel="Event")
    save(fig,"05_Quoting_Analysis.png")

# SECTION 06 — EXPERIMENT CONTROLLER AND DATA EXPORT
# Each trial supplies the SAME random price path and fill draws to each
# strategy, making comparisons less sensitive to different random inputs.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=RUNS, help="Trials per strategy and scenario")
    parser.add_argument("--show", action="store_true", help="Open interactive chart windows")
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("--trials must be at least 1")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    print(f"Python {sys.version.split()[0]} | NumPy {np.__version__} | pandas {pd.__version__} | Matplotlib {matplotlib.__version__}", flush=True)
    print(f"Running {args.trials * len(SCENARIOS) * len(STRATEGIES)} simulations.", flush=True)
    records=[]; traces={}
    for scenario in SCENARIOS:
        print("Running:",scenario,flush=True)
        for trial in range(args.trials):
            path=market_path(scenario,SEED+trial)
            for i,name in enumerate(STRATEGIES):
                result=simulate(path,i,trace=(trial==0))
                if trial==0:
                    metrics,df=result
                    traces[(scenario,name)]=df
                    df.to_csv(OUTPUT/f"{scenario.replace(' ','_')}_{name.replace(' ','_')}_trace.csv",index=False)
                else:
                    metrics=result
                records.append(dict(scenario=scenario,strategy=name,seed=SEED+trial,**metrics))
    # Convert each run's metrics into a table and aggregate across seeds.
    # loss_rate is the fraction of trials with negative liquidation-adjusted P&L.
    runs=pd.DataFrame(records)
    summary=runs.groupby(["scenario","strategy"],sort=False).agg(
        mean_net_pnl=("net_pnl","mean"),median_net_pnl=("net_pnl","median"),
        pnl_5th_percentile=("net_pnl",lambda s:s.quantile(.05)),
        pnl_95th_percentile=("net_pnl",lambda s:s.quantile(.95)),
        loss_rate=("net_pnl",lambda s:(s<0).mean()),
        mean_drawdown=("max_drawdown","mean"),mean_inventory=("avg_abs_inventory","mean"),
        mean_executions=("executions","mean"),mean_execution_pnl=("execution_pnl","mean"),
        mean_inventory_pnl=("inventory_pnl","mean")).reset_index()
    runs.to_csv(OUTPUT/"Monte_Carlo_Results.csv",index=False)
    summary.to_csv(OUTPUT/"Strategy_Performance_Summary.csv",index=False)
    pd.DataFrame.from_dict(SCENARIOS,orient="index",columns=["volatility_per_event","liquidity_multiplier","customer_buy_bias","price_jump"]).rename_axis("scenario").to_csv(OUTPUT/"Scenario_Assumptions.csv")
    print(summary.round(3).to_string(index=False))
    dashboards(traces,summary,runs)
    print(f"Completed {len(runs)} simulations. Outputs: {OUTPUT}")
    # PNGs are always exported; opening GUI windows is optional.
    plt.show()

# SECTION 07 — ENTRY POINT
# PyCharm runs this function when executing the script directly.
if __name__=="__main__":
    main()
