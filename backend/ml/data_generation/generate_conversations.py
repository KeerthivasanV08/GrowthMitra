"""Generator for conversations.csv (realistic multilingual & code-mixed MSME threads)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import CHANNELS, DATASET_SCHEMAS, INTENT_LABELS
from ml.data_generation.corpora import (
    ITEMS_EN,
    ITEMS_HI,
    ITEMS_HI_LATIN,
    ITEMS_TA,
    ITEMS_TA_LATIN,
    LOCS,
    MULTILINGUAL_INTENT_TEMPLATES,
    QTYS,
    TIMES,
    TIMES_HI,
    TIMES_TA,
)

BUSINESS_REPLIES = {
    "English": [
        "Thank you for reaching out! Here are the requested details and pricing for {item}.",
        "Yes, {item} is ready in stock for {loc}. Shall I share the booking link?",
        "We have noted your preferred slot for {time}. Looking forward to assisting you.",
        "Apologies for any delay. Our team is checking your {item} dispatch right away.",
    ],
    "Hindi": [
        "संपर्क करने के लिए धन्यवाद! {item} की जानकारी और कीमत यहाँ दी गई है।",
        "जी हाँ, {loc} के लिए {item} उपलब्ध है। क्या मैं बुकिंग लिंक भेज दूँ?",
        "हमने {time_hi} का समय नोट कर लिया है। जल्द ही आपसे जुड़ेंगे।",
        "देरी के लिए क्षमा चाहते हैं, हमारी टीम अभी {item} ऑर्डर की जाँच कर रही है।",
    ],
    "Tamil": [
        "தொடர்பு கொண்டமைக்கு நன்றி! {item} விவரங்கள் மற்றும் விலை இதோ.",
        "ஆம், {loc} பகுதிக்கு {item} கிடைக்கும். முன்பதிவு இணைப்பை அனுப்பவா?",
        "{time_ta} நேரத்தை குறித்துக் கொண்டோம். உங்களுக்கு உதவ காத்திருக்கிறோம்.",
        "தாமதத்திற்கு வருந்துகிறோம், உங்கள் {item} ஆர்டரை உடனே சரிபார்க்கிறோம்.",
    ],
    "Hinglish": [
        "Thanks for messaging! {item} ki latest details aur price niche share kar rahe hain.",
        "Ji haan, {loc} ke liye {item} ready hai. Booking link bhej dein?",
        "{time} ka slot note kar liya hai, hamari team aapse connect karegi.",
        "Sorry for delay ji, {item} dispatch abhi check karke update dete hain.",
    ],
    "Tanglish": [
        "Contact pannadhuku thanks! {item} details and price keela anuppi irukkom.",
        "Aama sir, {loc} ku {item} stock la irukku. Booking link send pannava?",
        "{time} slot note pannitom, enga team ungaluku call pannuvanga.",
        "Delay ku sorry sir, {item} tracking ippo check panni update panrom.",
    ],
}


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    campaigns_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 11,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")
    if campaigns_df is None:
        campaigns_df = pd.read_csv(RAW_SYNTHETIC_DIR / "campaigns.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    tenant_camp = campaigns_df.drop_duplicates("tenant_id").set_index("tenant_id")["campaign_id"]

    # Group messages into conversations (~3 messages per conversation)
    num_convs = max(n // 3, 1)
    conv_ids_pool = [f"CONV_{c:06d}" for c in range(1, num_convs + 1)]
    conv_lead_idx = rng.integers(0, len(leads_df), size=num_convs)

    msg_conv_num = np.arange(n) % num_convs
    turn_num = np.arange(n) // num_convs  # 0, 1, 2...

    l_idx = conv_lead_idx[msg_conv_num]
    l_sample = leads_df.iloc[l_idx].reset_index(drop=True)

    idx = np.arange(1, n + 1)
    message_ids = [f"MSG_{i:06d}" for i in idx]
    conversation_ids = [conv_ids_pool[c] for c in msg_conv_num]

    langs = l_sample["language"].to_numpy()
    scripts = l_sample["script"].to_numpy()
    statuses = l_sample["status"].to_numpy()

    # Turn 0 & 2 mostly lead; Turn 1 mostly business/agent
    sender_types = np.where(
        turn_num % 2 == 1,
        rng.choice(["business", "agent"], size=n, p=[0.65, 0.35]),
        "lead",
    )

    # Pick realistic intents based on lead status
    won_mask = statuses == "won"
    intents = np.where(
        won_mask,
        rng.choice(INTENT_LABELS, size=n, p=[0.18, 0.24, 0.32, 0.12, 0.04, 0.02, 0.00, 0.08]),
        rng.choice(INTENT_LABELS, size=n, p=[0.22, 0.19, 0.06, 0.10, 0.12, 0.14, 0.07, 0.10]),
    )

    item_idx = rng.integers(0, len(ITEMS_EN), size=n)
    loc_arr = rng.choice(LOCS, size=n)
    qty_arr = rng.choice(QTYS, size=n)
    time_idx = rng.integers(0, len(TIMES), size=n)

    messages = np.empty(n, dtype=object)
    for i in range(n):
        lang = langs[i]
        it_i = item_idx[i]
        if lang == "Hindi":
            item_str = ITEMS_HI[it_i]
        elif lang == "Tamil":
            item_str = ITEMS_TA[it_i]
        elif lang == "Hinglish":
            item_str = ITEMS_HI_LATIN[it_i]
        elif lang == "Tanglish":
            item_str = ITEMS_TA_LATIN[it_i]
        else:
            item_str = ITEMS_EN[it_i]

        t_i = time_idx[i]
        fmt = {
            "item": item_str,
            "loc": loc_arr[i],
            "qty": qty_arr[i],
            "time": TIMES[t_i],
            "time_hi": TIMES_HI[t_i],
            "time_ta": TIMES_TA[t_i],
        }
        if sender_types[i] == "lead":
            tmpl_list = MULTILINGUAL_INTENT_TEMPLATES[intents[i]][lang]
            tmpl, _ = tmpl_list[int(rng.integers(0, len(tmpl_list)))]
            messages[i] = tmpl.format(**fmt)
        else:
            rep_list = BUSINESS_REPLIES[lang]
            tmpl = rep_list[int(rng.integers(0, len(rep_list)))]
            messages[i] = tmpl.format(**fmt)

    lead_created = pd.to_datetime(l_sample["created_at"])
    # Increasing timestamps across turns
    msg_ts = lead_created + pd.to_timedelta(turn_num * 43200 + rng.integers(60, 21600, size=n), unit="s")

    reply_delays = np.where(
        np.isin(intents, ["defer", "unsubscribe"]),
        np.round(rng.uniform(7200.0, 172800.0, size=n), 1),
        np.where(
            won_mask,
            np.round(rng.uniform(45.0, 5400.0, size=n), 1),
            np.round(rng.uniform(120.0, 43200.0, size=n), 1),
        ),
    )

    channels = rng.choice(CHANNELS, size=n, p=[0.68, 0.08, 0.05, 0.05, 0.10, 0.04])
    camp_ids = tenant_camp.loc[l_sample["tenant_id"].to_numpy()].to_numpy()
    camp_ids = np.where(rng.random(n) < 0.35, "", camp_ids)

    df = pd.DataFrame(
        {
            "conversation_id": conversation_ids,
            "message_id": message_ids,
            "tenant_id": l_sample["tenant_id"].to_numpy(),
            "lead_id": l_sample["lead_id"].to_numpy(),
            "sender_type": sender_types,
            "message_text": messages,
            "language": langs,
            "script": scripts,
            "timestamp": msg_ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "reply_delay_seconds": reply_delays,
            "channel": channels,
            "campaign_id": camp_ids,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["conversations"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "conversations.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
