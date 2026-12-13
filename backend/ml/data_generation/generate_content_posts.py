"""Generator for content_posts.csv with varied angles, pillars, novelty, and outcome metrics."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import CONTENT_PILLARS, DATASET_SCHEMAS
from ml.data_generation.corpora import INDUSTRY_PROFILES

ANGLES = [
    "behind_the_scenes",
    "buyer_checklist",
    "seasonal_care",
    "local_craft_spotlight",
    "problem_solution",
    "transparent_pricing",
    "founder_note",
    "quick_comparison",
]

CAPTION_TEMPLATES = {
    ("product", "English"): "Inside our {city} {ind} studio: how we inspect every {prod} before it reaches {target}.",
    ("product", "Hindi"): "{city} के {biz} में {prod} की हर बारीकी की जांच — {target} के लिए भरोसेमंद विकल्प।",
    ("product", "Tamil"): "{city} {biz} கடையில் {prod} தரம் ஒவ்வொரு கட்டத்திலும் சரிபார்க்கப்படுகிறது.",
    ("product", "Hinglish"): "{city} ke {biz} mein {prod} ki har detail check hoti hai taaki aapko best value mile.",
    ("product", "Tanglish"): "{city} {biz} la {prod} quality ovvoru stage-layum check panni deliver panrom.",
    ("story", "English"): "Why {biz} started in {city}: building honest {ind} standards one local order at a time.",
    ("story", "Hindi"): "{city} में {biz} की शुरुआत एक सरल सोच से हुई — {ind} में सच्ची गुणवत्ता और समय पर सेवा।",
    ("story", "Tamil"): "{city}-இல் {biz} தொடங்கிய காரணம்: {ind} துறையில் நேர்மையான சேவையும் தரமும்.",
    ("story", "Hinglish"): "{city} mein {biz} ki shuruwat ek simple goal se hui: {ind} mein honest quality dena.",
    ("story", "Tanglish"): "{city} la {biz} aarambicha kaaranam onne dhaan: {ind} la genuine quality-um nambikkaiyum.",
    ("proof", "English"): "Verified workshop quality check at {biz} ({city}): transparent specs and GST-ready billing for {prod}.",
    ("proof", "Hindi"): "{biz} ({city}) में {prod} के साथ स्पष्ट स्पेसिफिकेशन और पक्का जीएसटी बिल हमेशा शामिल है।",
    ("proof", "Tamil"): "{biz} ({city}) வழங்கும் {prod} உடன் முழு விவரங்களும் ஜிஎஸ்டி ரசீதும் உறுதி.",
    ("proof", "Hinglish"): "{biz} ({city}) mein har {prod} order ke saath transparent specs aur GST bill milta hai.",
    ("proof", "Tanglish"): "{biz} ({city}) la {prod} order kooda clear specs-um GST bill-um kandippa kedaikum.",
    ("education", "English"): "3 things {target} should verify before buying {prod} in {city} — a quick {angle} guide by {biz}.",
    ("education", "Hindi"): "{city} में {prod} खरीदने से पहले 3 जरूरी बातें जो हर ग्राहक को जांचनी चाहिए — {biz} गाइड।",
    ("education", "Tamil"): "{city}-இல் {prod} வாங்கும் முன் கவனிக்க வேண்டிய 3 முக்கிய விஷயங்கள் — {biz} வழிகாட்டி.",
    ("education", "Hinglish"): "{city} mein {prod} lene se pehle yeh 3 cheezein zaroor check karein — {biz} buyer guide.",
    ("education", "Tanglish"): "{city} la {prod} vaanguradhukku munnaadi indha 3 vishayam check pannunga — {biz} guide.",
    ("offer", "English"): "Seasonal bundle at {biz}, {city}: save on {prod} orders booked via WhatsApp this week.",
    ("offer", "Hindi"): "{city} के {biz} पर इस सप्ताह {prod} की बुकिंग पर विशेष मौसमी बचत उपलब्ध है।",
    ("offer", "Tamil"): "{city} {biz}-இல் இந்த வாரம் {prod} முன்பதிவுக்கு சிறப்பு பருவகால சலுகை.",
    ("offer", "Hinglish"): "{city} ke {biz} par is week WhatsApp se {prod} book karne par special seasonal offer!",
    ("offer", "Tanglish"): "{city} {biz} la indha week WhatsApp moolama {prod} book panna special seasonal offer!",
}


def generate(
    businesses_df: Optional[pd.DataFrame] = None,
    campaigns_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 14,
) -> pd.DataFrame:
    if businesses_df is None:
        businesses_df = pd.read_csv(RAW_SYNTHETIC_DIR / "businesses.csv")
    if campaigns_df is None:
        campaigns_df = pd.read_csv(RAW_SYNTHETIC_DIR / "campaigns.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    c_idx = rng.integers(0, len(campaigns_df), size=n)
    c_sample = campaigns_df.iloc[c_idx].reset_index(drop=True)

    biz_map = businesses_df.set_index("tenant_id")
    b_sample = biz_map.loc[c_sample["tenant_id"].to_numpy()].reset_index(drop=True)

    idx = np.arange(1, n + 1)
    post_ids = [f"PST_{i:06d}" for i in idx]

    pillars = rng.choice(CONTENT_PILLARS, size=n, p=[0.26, 0.20, 0.16, 0.22, 0.16])
    angles = rng.choice(ANGLES, size=n)
    langs = b_sample["preferred_language"].to_numpy()
    cities = b_sample["city"].to_numpy()
    inds = b_sample["industry"].to_numpy()
    biz_names = b_sample["business_name"].to_numpy()
    targets = b_sample["target_customer"].to_numpy()

    captions = np.empty(n, dtype=object)
    for i in range(n):
        ind = inds[i]
        prods = INDUSTRY_PROFILES[ind]["products"]
        prod = prods[int(rng.integers(0, len(prods)))]
        tmpl = CAPTION_TEMPLATES[(pillars[i], langs[i])]
        captions[i] = tmpl.format(
            city=cities[i],
            ind=ind,
            prod=prod,
            target=targets[i],
            biz=biz_names[i],
            angle=angles[i].replace("_", " "),
        )

    sim_score = np.round(rng.beta(2.2, 5.0, size=n), 4)
    novelty_score = np.round(100.0 * (1.0 - sim_score), 2)
    claim_status = rng.choice(["verified", "verified_with_disclaimer", "flagged_unverified"], size=n, p=[0.74, 0.18, 0.08])
    approval_status = np.where(
        claim_status == "flagged_unverified",
        rng.choice(["rejected", "needs_edit"], size=n, p=[0.6, 0.4]),
        rng.choice(["approved", "pending_owner_review"], size=n, p=[0.85, 0.15]),
    )

    pub_dt = pd.to_datetime(c_sample["start_date"]) + pd.to_timedelta(rng.integers(0, 20, size=n), unit="D")
    # Higher novelty boosts engagement efficiency
    impressions = rng.integers(120, 6500, size=n)
    ctr = np.clip(0.015 + 0.0004 * novelty_score + rng.normal(0, 0.006, size=n), 0.005, 0.14)
    clicks = np.minimum(impressions, np.maximum(0, np.round(impressions * ctr).astype(int)))
    leads_gen = np.minimum(clicks, np.round(clicks * rng.uniform(0.04, 0.25, size=n)).astype(int))
    sales_gen = np.minimum(leads_gen, np.round(leads_gen * rng.uniform(0.08, 0.35, size=n)).astype(int))

    df = pd.DataFrame(
        {
            "post_id": post_ids,
            "tenant_id": c_sample["tenant_id"].to_numpy(),
            "campaign_id": c_sample["campaign_id"].to_numpy(),
            "caption": captions,
            "content_language": langs,
            "content_angle": angles,
            "content_pillar": pillars,
            "novelty_score": novelty_score,
            "similarity_score": sim_score,
            "claim_check_status": claim_status,
            "approval_status": approval_status,
            "published_at": pub_dt.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "impressions": impressions,
            "clicks": clicks,
            "leads_generated": leads_gen,
            "sales_generated": sales_gen,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["content_posts"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "content_posts.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
