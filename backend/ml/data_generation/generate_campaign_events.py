"""Generator for campaign_events.csv respecting treatment/control/ineligible & funnel order."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS


def generate(
    assignments_df: Optional[pd.DataFrame] = None,
    campaigns_df: Optional[pd.DataFrame] = None,
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 17,
) -> pd.DataFrame:
    if assignments_df is None:
        assignments_df = pd.read_csv(RAW_SYNTHETIC_DIR / "campaign_assignments.csv")
    if campaigns_df is None:
        campaigns_df = pd.read_csv(RAW_SYNTHETIC_DIR / "campaigns.csv")
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    camp_ch = campaigns_df.set_index("campaign_id")["channel"].to_dict()
    lead_budget = leads_df.set_index("lead_id")["budget_max"].to_dict()

    # Never send marketing events to ineligible leads
    eligible_df = assignments_df[assignments_df["group_assignment"].isin(["treatment", "control"])].copy()
    treat_df = eligible_df[eligible_df["group_assignment"] == "treatment"].reset_index(drop=True)
    ctrl_df = eligible_df[eligible_df["group_assignment"] == "control"].reset_index(drop=True)

    rows = []
    ev_counter = 1

    # Generate valid ordered sequences for treatment leads
    for i in range(len(treat_df)):
        row = treat_df.iloc[i]
        cid = row["campaign_id"]
        lid = row["lead_id"]
        tid = row["tenant_id"]
        ch = camp_ch.get(cid, "WhatsApp")
        t0 = pd.Timestamp(row["assignment_timestamp"]) + pd.Timedelta(minutes=int(rng.integers(5, 180)))
        code = f"TRK_{cid[-6:]}_{lid[-6:]}"
        bmax = float(lead_budget.get(lid, 2500.0))

        # 1. delivered
        rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, "delivered", t0, code, ch, 0.0))
        ev_counter += 1

        u = rng.random()
        if u < 0.03:
            t_opt = t0 + pd.Timedelta(minutes=int(rng.integers(10, 1440)))
            rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, "opted_out", t_opt, code, ch, 0.0))
            ev_counter += 1
        elif u < 0.68:
            t_open = t0 + pd.Timedelta(minutes=int(rng.integers(5, 720)))
            rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, "opened", t_open, code, ch, 0.0))
            ev_counter += 1
            if rng.random() < 0.45:
                t_clk = t_open + pd.Timedelta(minutes=int(rng.integers(1, 240)))
                rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, "clicked", t_clk, code, ch, 0.0))
                ev_counter += 1
                if rng.random() < 0.55:
                    t_rep = t_clk + pd.Timedelta(minutes=int(rng.integers(2, 360)))
                    ev_t = "replied" if rng.random() < 0.6 else "enquiry"
                    rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, ev_t, t_rep, code, ch, 0.0))
                    ev_counter += 1
                    # Incremental treatment conversion (~16% of all treatment leads)
                    if rng.random() < 0.88:
                        t_pur = t_rep + pd.Timedelta(hours=int(rng.integers(2, 120)))
                        pur_type = "offline_conversion" if rng.random() < 0.38 else "purchase"
                        rev = round(bmax * float(rng.uniform(0.75, 1.1)), 2)
                        rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, pur_type, t_pur, code, ch, rev))
                        ev_counter += 1

    # Control leads have organic baseline conversions (~9%) with NO marketing delivered/opened/clicked events
    for i in range(len(ctrl_df)):
        row = ctrl_df.iloc[i]
        cid = row["campaign_id"]
        lid = row["lead_id"]
        tid = row["tenant_id"]
        ch = camp_ch.get(cid, "WhatsApp")
        t0 = pd.Timestamp(row["assignment_timestamp"]) + pd.Timedelta(hours=int(rng.integers(4, 96)))
        code = f"CTL_{cid[-6:]}_{lid[-6:]}"
        bmax = float(lead_budget.get(lid, 2500.0))

        if rng.random() < 0.16:
            rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, "enquiry", t0, code, ch, 0.0))
            ev_counter += 1
            if rng.random() < 0.55:
                t_pur = t0 + pd.Timedelta(hours=int(rng.integers(2, 120)))
                pur_type = "offline_conversion" if rng.random() < 0.45 else "purchase"
                rev = round(bmax * float(rng.uniform(0.70, 1.05)), 2)
                rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, pur_type, t_pur, code, ch, rev))
                ev_counter += 1

    # Ensure >= num_rows by adding follow-up engagement steps for additional treatment responders
    t_idx = 0
    while len(rows) < num_rows and len(treat_df) > 0:
        row = treat_df.iloc[t_idx % len(treat_df)]
        cid = row["campaign_id"]
        lid = row["lead_id"]
        tid = row["tenant_id"]
        ch = camp_ch.get(cid, "WhatsApp")
        t0 = pd.Timestamp(row["assignment_timestamp"]) + pd.Timedelta(days=int(rng.integers(1, 14)))
        code = f"TRK_{cid[-6:]}_{lid[-6:]}"
        rows.append((f"CEV_{ev_counter:06d}", tid, cid, lid, "replied", t0, code, ch, 0.0))
        ev_counter += 1
        t_idx += 1

    df = pd.DataFrame(
        rows,
        columns=[
            "event_id",
            "tenant_id",
            "campaign_id",
            "lead_id",
            "event_type",
            "event_timestamp",
            "tracking_code",
            "channel",
            "attributed_revenue",
        ],
    )
    df["event_timestamp"] = pd.to_datetime(df["event_timestamp"]).dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    df["data_source"] = "synthetic"
    df["record_version"] = CONFIG.record_version
    return df[DATASET_SCHEMAS["campaign_events"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "campaign_events.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
