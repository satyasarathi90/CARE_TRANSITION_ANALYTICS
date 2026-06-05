# Executive Summary: Care Transition Efficiency & Placement Outcome Analytics

## Purpose
This project provides a process-efficiency and placement-outcome analytics view of the UAC care transition pipeline. Instead of focusing only on aggregate custody counts, it models the pipeline as a daily flow from:

**CBP custody → HHS care → Sponsor placement/exits**

The goal is to make delays, efficiency failures, and outcome instability visible earlier and more consistently.

## Key KPIs
The system computes three core ratio-based performance indicators:

1. **Transfer Efficiency Ratio**
   - Transfers ÷ CBP custody (active)
   - Measures CBP → HHS transition speed

2. **Discharge Effectiveness Index**
   - Discharges ÷ HHS care (active)
   - Measures daily placement success rate relative to active HHS population

3. **Pipeline Throughput Rate**
   - Total exits ÷ total entries
   - Measures whether overall pipeline exits are keeping pace with inflows

Additional operational analytics include:

- **Backlog Accumulation Rate (heuristic)** to flag sustained imbalance periods (risk of queue growth)
- **Outcome Stability Score** to quantify variability in discharge effectiveness over time

## Bottleneck Detection
Backlog and delay periods are detected using a sustained-threshold heuristic on the smoothed imbalance signal. When the backlog severity signal exceeds a data-driven threshold for at least a minimum duration (5 consecutive days in the current implementation), the dashboard flags the start/end window and the peak severity.

## Temporal Pattern Insights
The dashboard supports identifying whether transitions differ by:

- weekday vs weekend patterns
- overall month-over-month trends (via date filtering)

This enables targeted operational scheduling and staffing decisions.

## Recommendations (What Decision-Makers Can Do)
Based on the analytic model, stakeholders can:

1. **Use transfer efficiency as an early-warning signal**
   - Declines suggest downstream queue pressure is likely.

2. **Use discharge effectiveness to monitor placement reliability**
   - Sustained drops indicate placement outcomes are worsening.

3. **Focus improvement efforts on detected backlog windows**
   - These windows represent systemic imbalance rather than isolated daily volatility.

4. **Track outcome stability, not just average performance**
   - Intermittent failure modes are captured by stability scoring.

## Deliverables
- Streamlit dashboard (live interactive analytics)
- Research paper: `docs/research_paper.md`
- Executive summary: `docs/executive_summary.md`

## Files in this project
- Dashboard: `app.py`
- Computation: `src/analytics.py`, `src/backlog.py`
- Dataset: `data/fixed_dataset.csv`

