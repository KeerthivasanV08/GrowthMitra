"""Reusable leakage-safe temporal feature engineering functions."""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_temporal_event_features(
    leads_df: pd.DataFrame,
    events_df: pd.DataFrame,
    prediction_ts_col: str = "prediction_timestamp",
) -> pd.DataFrame:
    """Aggregate lead events strictly at or before each lead's prediction_timestamp."""
    ev = events_df.merge(
        leads_df[["lead_id", prediction_ts_col]],
        on="lead_id",
        how="inner",
    )
    ev["event_ts"] = pd.to_datetime(ev["event_timestamp"], utc=True)
    ev["pred_ts"] = pd.to_datetime(ev[prediction_ts_col], utc=True)
    # Leakage guard: keep ONLY events <= prediction_timestamp
    ev = ev[ev["event_ts"] <= ev["pred_ts"]].copy()

    counts = ev.pivot_table(
        index="lead_id",
        columns="event_type",
        values="event_id",
        aggfunc="count",
        fill_value=0,
    )
    for col in ["enquiry", "price_request", "quotation_request", "brochure_request", "callback_request", "referral"]:
        if col not in counts.columns:
            counts[col] = 0

    out = pd.DataFrame({"lead_id": leads_df["lead_id"]})
    feat_map = pd.DataFrame(
        {
            "lead_id": counts.index,
            "enquiry_count": counts["enquiry"].to_numpy(),
            "price_request_count": counts["price_request"].to_numpy(),
            "quotation_request_count": counts["quotation_request"].to_numpy(),
            "brochure_request_count": counts["brochure_request"].to_numpy(),
            "callback_request_count": counts["callback_request"].to_numpy(),
            "referral_signal": (counts["referral"].to_numpy() > 0).astype(int),
            "total_pre_cutoff_events": counts.sum(axis=1).to_numpy(),
        }
    )
    return out.merge(feat_map, on="lead_id", how="left").fillna(0)


def compute_temporal_interaction_features(
    leads_df: pd.DataFrame,
    interactions_df: pd.DataFrame,
    prediction_ts_col: str = "prediction_timestamp",
) -> pd.DataFrame:
    """Aggregate lead communication metrics strictly <= prediction_timestamp."""
    it = interactions_df.merge(
        leads_df[["lead_id", "created_at", prediction_ts_col]],
        on="lead_id",
        how="inner",
    )
    it["int_ts"] = pd.to_datetime(it["interaction_timestamp"], utc=True)
    it["pred_ts"] = pd.to_datetime(it[prediction_ts_col], utc=True)
    it["lead_ts"] = pd.to_datetime(it["created_at"], utc=True)
    # Leakage guard
    it = it[it["int_ts"] <= it["pred_ts"]].copy()

    it["is_inbound"] = (it["direction"] == "inbound").astype(int)
    it["is_outbound"] = (it["direction"] == "outbound").astype(int)
    it["response_time_seconds"] = pd.to_numeric(it["response_time_seconds"], errors="coerce").fillna(3600.0)

    agg = (
        it.groupby("lead_id")
        .agg(
            last_int_ts=("int_ts", "max"),
            pred_ts=("pred_ts", "first"),
            lead_ts=("lead_ts", "first"),
            average_response_time=("response_time_seconds", "mean"),
            median_response_time=("response_time_seconds", "median"),
            inbound_cnt=("is_inbound", "sum"),
            outbound_cnt=("is_outbound", "sum"),
            total_interactions=("interaction_id", "count"),
        )
        .reset_index()
    )
    agg["days_since_last_interaction"] = np.maximum(
        0.0,
        (agg["pred_ts"] - agg["last_int_ts"]).dt.total_seconds() / 86400.0,
    ).round(3)
    window_days = np.maximum(1.0, (agg["pred_ts"] - agg["lead_ts"]).dt.total_seconds() / 86400.0)
    agg["engagement_frequency"] = np.round(agg["total_interactions"] / window_days, 4)
    agg["reply_rate"] = np.round(
        np.where(agg["outbound_cnt"] > 0, np.minimum(1.0, agg["inbound_cnt"] / agg["outbound_cnt"]), np.where(agg["inbound_cnt"] > 0, 1.0, 0.0)),
        4,
    )

    # Time since last outbound message
    outbound_last = (
        it[it["is_outbound"] == 1]
        .groupby("lead_id")
        .agg(last_out=("int_ts", "max"), pred_ts=("pred_ts", "first"))
        .reset_index()
    )
    outbound_last["time_since_last_outbound_hours"] = np.maximum(
        0.0, (outbound_last["pred_ts"] - outbound_last["last_out"]).dt.total_seconds() / 3600.0
    ).round(2)

    base = pd.DataFrame({"lead_id": leads_df["lead_id"]})
    merged = base.merge(
        agg[
            [
                "lead_id",
                "days_since_last_interaction",
                "average_response_time",
                "median_response_time",
                "reply_rate",
                "engagement_frequency",
                "outbound_cnt",
            ]
        ],
        on="lead_id",
        how="left",
    ).merge(outbound_last[["lead_id", "time_since_last_outbound_hours"]], on="lead_id", how="left")

    merged["days_since_last_interaction"] = merged["days_since_last_interaction"].fillna(30.0)
    merged["average_response_time"] = merged["average_response_time"].fillna(14400.0).round(2)
    merged["median_response_time"] = merged["median_response_time"].fillna(14400.0).round(2)
    merged["reply_rate"] = merged["reply_rate"].fillna(0.0)
    merged["engagement_frequency"] = merged["engagement_frequency"].fillna(0.0)
    merged["outbound_cnt"] = merged["outbound_cnt"].fillna(0).astype(int)
    merged["time_since_last_outbound_hours"] = merged["time_since_last_outbound_hours"].fillna(720.0)
    return merged


def compute_prior_purchase_history(
    leads_df: pd.DataFrame,
    sales_df: pd.DataFrame,
    prediction_ts_col: str = "prediction_timestamp",
) -> pd.DataFrame:
    """Count prior verified purchases for the same customer_id strictly before lead creation."""
    lead_cust_map = leads_df[["lead_id", "customer_id"]].drop_duplicates()
    sales_with_cust = sales_df.merge(lead_cust_map, on="lead_id", how="inner")
    sales_with_cust["tx_ts"] = pd.to_datetime(sales_with_cust["transaction_date"], utc=True)

    joined = leads_df[["lead_id", "customer_id", "created_at", prediction_ts_col]].merge(
        sales_with_cust[["customer_id", "sale_id", "amount", "tx_ts"]],
        on="customer_id",
        how="left",
    )
    joined["lead_ts"] = pd.to_datetime(joined["created_at"], utc=True)
    # Strictly before lead creation to guarantee zero future conversion leakage
    prior = joined[joined["tx_ts"] < joined["lead_ts"]]

    agg = (
        prior.groupby("lead_id")
        .agg(
            purchase_history=("sale_id", "count"),
            historical_monetary_value=("amount", "sum"),
        )
        .reset_index()
    )
    out = pd.DataFrame({"lead_id": leads_df["lead_id"]}).merge(agg, on="lead_id", how="left")
    out["purchase_history"] = out["purchase_history"].fillna(0).astype(int)
    out["historical_monetary_value"] = out["historical_monetary_value"].fillna(0.0).round(2)
    return out
