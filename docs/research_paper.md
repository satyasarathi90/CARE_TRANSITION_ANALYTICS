# Care Transition Efficiency & Placement Outcome Analytics

## Abstract
This report proposes and demonstrates a process-efficiency analytics approach for the UAC (Unaccompanied Alien Children) care transition pipeline. Rather than only monitoring aggregate custody counts, the analysis models the system as a multi-stage flow: **CBP custody → HHS care → Sponsor placement/exits**. We derive time-series performance indicators (transfer efficiency, discharge effectiveness, throughput, backlog accumulation signals, and outcome stability) and use them to identify sustained delays and periods of improved or degraded pipeline performance.

## 1. Background
The UAC program functions as an end-to-end care pipeline where speed, continuity, and reliability are critical to policy and humanitarian outcomes. Existing operational visibility often emphasizes *capacities* (e.g., counts of children in custody), but insufficient analytical structure exists to answer process questions such as:

- How efficiently are children transferred from CBP to HHS?
- Do discharges keep pace with inflows?
- When and where do backlogs accumulate?
- Are placement outcomes improving or worsening over time?

## 2. Data Description
The dashboard and analysis use a daily dataset with the following fields:

- **Date** (reporting date)
- **Children apprehended and placed in CBP custody** (daily intake)
- **Children in CBP custody** (active CBP load)
- **Children transferred out of CBP custody** (flow into HHS)
- **Children in HHS Care** (active HHS load)
- **Children discharged from HHS Care** (successful sponsor placements/exits)

A sample dataset is included at:

- `data/fixed_dataset.csv`

## 3. Methodology

### 3.1 Pipeline Modeling
We model the system as a directed flow pipeline with daily movements between stages:

1. **CBP custody**
2. **HHS care**
3. **Sponsor placement / exits**

The dataset contains sufficient stage totals and flows to compute *ratio-based* indicators that are comparable across time:

- Transfers reflect movement from CBP toward HHS.
- Discharges reflect movement from HHS toward successful placement.

### 3.2 Transition Efficiency Metrics
Let:

- `CBP_active[t]` = children in CBP custody at day *t*
- `CBP_in[t]` = children apprehended and placed in CBP custody at day *t*
- `CBP_to_HHS[t]` = children transferred out of CBP custody at day *t*
- `HHS_active[t]` = children in HHS care at day *t*
- `HHS_discharged[t]` = children discharged from HHS care at day *t*

We compute:

**(1) Transfer Efficiency Ratio**

- **Transfers ÷ CBP Active**
- `transfer_efficiency_ratio[t] = CBP_to_HHS[t] / CBP_active[t]`

Interpretation:
- Higher values indicate that a larger fraction of the active CBP population is being transitioned to HHS each day.

**(2) Discharge Effectiveness Index**

- **Discharges ÷ HHS Active**
- `discharge_effectiveness_index[t] = HHS_discharged[t] / HHS_active[t]`

Interpretation:
- Higher values indicate that a larger fraction of the active HHS population exits successfully each day.

**(3) Pipeline Throughput Rate**

- **Total exits ÷ Total entries**
- `pipeline_throughput_rate[t] = HHS_discharged[t] / CBP_in[t]`

Interpretation:
- Helps evaluate whether discharges keep pace with inflows.

### 3.3 Backlog & Delay Identification
Operationally, sustained imbalance between entries and exits is a practical backlog indicator.

We define a daily imbalance:

- `daily_imbalance[t] = CBP_in[t] - HHS_discharged[t]`

We then compute a smoothed absolute imbalance over a rolling window (14 days in the implementation) and normalize by CBP active to obtain a heuristic **Backlog Accumulation Rate**:

- `backlog_accumulation_rate[t] = |rolling_mean(daily_imbalance)| / CBP_active[t]`

To detect sustained backlog accumulation, the dashboard further identifies periods where the backlog signal exceeds a data-driven threshold (median + IQR/2) for at least 5 consecutive days.

### 3.4 Outcome Stability Analysis
To evaluate whether discharge performance is consistent (not just high), we compute an **Outcome Stability Score**:

- Based on rolling variability of the discharge effectiveness index.
- Implemented as: `1 - CV` where CV is coefficient of variation in a rolling window.
- Scores are clipped to `[0, 1]`.

Interpretation:
- Higher scores indicate more stable placement performance.

### 3.5 Temporal Pattern Analysis
We include weekday vs. weekend comparisons by aggregating average transfer/discharge efficiency across weekend indicators.

## 4. Implementation
The dashboard and supporting computation are implemented in:

- `app.py`
- `src/analytics.py`
- `src/backlog.py`
- `src/data_loader.py`
- `src/config.py`

The Streamlit UI supports:

- Date range selection
- Ratio metric visualization over time
- Backlog detection tables and backlog severity chart
- Weekday/weekend efficiency comparison

## 5. Example Findings (How to Use the Dashboard)
While this report describes the analytical approach, the concrete findings depend on the chosen date range.

A typical workflow:

1. Select a date window in the Streamlit sidebar.
2. Review KPI metrics at the top:
   - Transfer Efficiency Ratio
   - Discharge Effectiveness Index
   - Throughput Rate
3. Inspect time-series charts:
   - Detect sustained decreases (likely transitions slowing)
   - Detect sudden spikes (often short-term operational changes)
4. Review backlog detection:
   - Look for returned start/end date ranges
   - Confirm severity with the backlog severity area chart
5. Review outcome stability:
   - Identify periods with low stability (high variability)

## 6. Policy & Operational Recommendations
Based on the analytic model, the following actionable recommendations are typically supported:

1. **Use transfer efficiency as an operational early-warning metric**
   - If transfer efficiency declines while CBP active remains high, downstream HHS may face rising backlog.

2. **Use discharge effectiveness as a placement reliability metric**
   - If discharge effectiveness declines or becomes unstable, placement outcomes may degrade.

3. **Target backlog accumulation periods with root-cause analysis**
   - Sustained high backlog accumulation rates indicate systemic imbalance—use these periods to guide staffing, process change, or partner coordination.

4. **Incorporate stability monitoring into performance governance**
   - High averages with low stability may conceal intermittent failure modes.

## 7. Limitations
- Ratio-based metrics rely on the quality and consistency of reported stage totals.
- Backlog accumulation is a heuristic derived from imbalance signals; it is not a direct measurement of time-in-system.
- If the dataset has missing days, smoothing can partially obscure abrupt changes.

## 8. Future Work
- Add explicit backlog accumulation rate alerting (threshold-based) in the dashboard.
- Add tunable rolling window size and minimum duration for backlog detection.
- Extend the model to estimate effective time-to-transition using lead/lag cross-correlation.
- Produce a formalized executive reporting view (PDF export or stakeholder-ready summary).

## 9. Conclusion
This project reframes care transition analytics as **process efficiency and placement outcome monitoring**. By modeling CBP-to-HHS transitions and HHS discharges as a flow pipeline, we derive measurable KPIs, identify sustained delays via backlog accumulation heuristics, and evaluate outcome stability over time. The resulting analytics support faster reunification by making operational bottlenecks visible.

