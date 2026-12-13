"""Generator for brand_stories.csv (synthetic MSME brand narratives for grounded RAG)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, STORY_TYPES

STORY_FRAMES = {
    "founder_story": {
        "English": "Started in {city} by {owner} in {year}, {biz} grew from a small workshop into a trusted {ind} brand serving {target}.",
        "Hindi": "{city} में {year} में {owner} द्वारा शुरू की गई {biz} आज {ind} क्षेत्र में {target} की भरोसेमंद पहचान बन चुकी है।",
        "Tamil": "{city} நகரில் {year}-இல் {owner} தொடங்கிய {biz}, இன்று {ind} துறையில் {target} மக்களின் நம்பிக்கையைப் பெற்றுள்ளது.",
        "Hinglish": "{city} mein {year} mein {owner} ne {biz} shuru kiya tha, aur aaj yeh {ind} mein {target} ka trusted naam hai.",
        "Tanglish": "{city} la {year} la {owner} start panna {biz}, innaiku {ind} sector la {target} kitta romba trusted ah irukku.",
    },
    "product_story": {
        "English": "Every batch at {biz} in {city} is quality-checked locally so {ind} buyers receive dependable value.",
        "Hindi": "{city} स्थित {biz} में हर उत्पाद की स्थानीय स्तर पर गुणवत्ता जांच की जाती है।",
        "Tamil": "{city} {biz} தயாரிப்புகள் ஒவ்வொன்றும் உள்ளூரிலேயே தரப் பரிசோதனை செய்யப்படுகின்றன.",
        "Hinglish": "{city} ke {biz} mein har product ko dispatch se pehle careful quality check se guzara jata hai.",
        "Tanglish": "{city} {biz} la ovvoru product-um dispatch munnaadi strict quality check panni tharom.",
    },
    "craftsmanship": {
        "English": "Our skilled team in {city} blends traditional {ind} techniques with modern finishing at {biz}.",
        "Hindi": "{city} में {biz} की टीम पारंपरिक कारीगरी को आधुनिक फिनिशिंग के साथ जोड़ती है।",
        "Tamil": "{city} {biz} குழுவினர் பாரம்பரிய திறனை நவீன நேர்த்தியுடன் இணைத்து உருவாக்குகின்றனர்.",
        "Hinglish": "{city} mein {biz} ke karigar paramparik craft aur modern design ka best mix banate hain.",
        "Tanglish": "{city} {biz} la namma artisans traditional skill-oda modern finishing mix panni tharaanga.",
    },
    "customer_story": {
        "English": "[Synthetic Prototype Story] A regular family client in {city} chose {biz} for transparent {ind} service and timely delivery.",
        "Hindi": "[सिंथेटिक प्रोटोटाइप] {city} के एक नियमित ग्राहक ने {biz} की पारदर्शी {ind} सेवा को चुना।",
        "Tamil": "[செயற்கை முன்மாதிரி] {city} வாடிக்கையாளர் ஒருவர் {biz} நிறுவனத்தின் வெளிப்படையான {ind} சேவையைப் பாராட்டினார்.",
        "Hinglish": "[Synthetic Prototype] {city} ke ek regular customer ne {biz} ki honest {ind} service ke liye repeat order diya.",
        "Tanglish": "[Synthetic Prototype] {city} la irukkura oru regular client {biz} oda genuine {ind} service-க்காக repeat order kuduthanga.",
    },
    "local_community": {
        "English": "{biz} partners with neighborhood suppliers across {city} to keep sourcing sustainable and local.",
        "Hindi": "{biz} अपने {city} क्षेत्र के स्थानीय सप्लायरों के साथ मिलकर टिकाऊ रोजगार को बढ़ावा देता है।",
        "Tamil": "{city} சுற்றுவட்டார உள்ளூர் சப்ளையர்களுடன் இணைந்து {biz} நிலையான வளர்ச்சியை உருவாக்குகிறது.",
        "Hinglish": "{biz} apne {city} neighborhood ke local suppliers ke saath milkar community growth ko support karta hai.",
        "Tanglish": "{biz} namma {city} local suppliers kooda serndhu sustainable community growth-ku support panrom.",
    },
    "festival": {
        "English": "For every festive season in {city}, {biz} curates thoughtful {ind} collections tailored to family traditions.",
        "Hindi": "{city} में हर त्योहार के मौसम में {biz} परिवारों की परंपरा के अनुसार विशेष {ind} संग्रह लाता है।",
        "Tamil": "{city} பண்டிகை காலங்களில் குடும்ப பாரம்பரியத்திற்கு ஏற்ப {biz} சிறப்பு {ind} தொகுப்புகளை வழங்குகிறது.",
        "Hinglish": "{city} ke festive season ke liye {biz} har saal special {ind} collections tayyar karta hai.",
        "Tanglish": "{city} festival season ku {biz} la special family-friendly {ind} collection ready pannirukkom.",
    },
    "business_milestone": {
        "English": "Over {age} months in {city}, {biz} has served thousands of local orders with transparent billing.",
        "Hindi": "{city} में {age} महीनों के सफर में {biz} ने हजारों ग्राहकों को पारदर्शी बिलिंग के साथ सेवा दी है।",
        "Tamil": "{city} நகரில் {age} மாத பயணத்தில் {biz} ஆயிரக்கணக்கான ஆர்டர்களை நேர்மையுடன் வழங்கியுள்ளது.",
        "Hinglish": "{city} mein {age} months ki journey mein {biz} ne thousands of local orders deliver kiye hain.",
        "Tanglish": "{city} la {age} months journey la {biz} thousands of local orders transparent-ah deliver pannirukku.",
    },
}

TONES = ["warm", "trustworthy", "authentic", "celebratory", "informative"]
OWNERS = ["Karthik", "Priya", "Ramesh", "Ananya", "Suresh", "Deepa", "Arjun", "Meenakshi"]


def generate(
    businesses_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 13,
) -> pd.DataFrame:
    if businesses_df is None:
        businesses_df = pd.read_csv(RAW_SYNTHETIC_DIR / "businesses.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    b_idx = rng.integers(0, len(businesses_df), size=n)
    b_sample = businesses_df.iloc[b_idx].reset_index(drop=True)

    idx = np.arange(1, n + 1)
    story_ids = [f"STR_{i:06d}" for i in idx]

    story_types = rng.choice(STORY_TYPES, size=n, p=[0.18, 0.22, 0.14, 0.10, 0.12, 0.14, 0.10])
    langs = b_sample["preferred_language"].to_numpy()
    tones = rng.choice(TONES, size=n)
    approved = rng.random(n) < 0.82

    owners = rng.choice(OWNERS, size=n)
    years = rng.integers(2010, 2025, size=n)
    cities = b_sample["city"].to_numpy()
    biz_names = b_sample["business_name"].to_numpy()
    inds = b_sample["industry"].to_numpy()
    targets = b_sample["target_customer"].to_numpy()
    ages = b_sample["business_age_months"].to_numpy()

    texts = [
        STORY_FRAMES[st][lg].format(
            city=c, owner=ow, year=yr, biz=bz, ind=ind, target=tgt, age=ag
        )
        for st, lg, c, ow, yr, bz, ind, tgt, ag in zip(
            story_types, langs, cities, owners, years, biz_names, inds, targets, ages
        )
    ]

    consent_ref = np.where(
        (story_types == "customer_story") & approved,
        [f"CUST_CONSENT_SYNTH_{i:06d}" for i in idx],
        np.where(approved, [f"OWNER_APPROVED_{i:06d}" for i in idx], ""),
    )

    b_created = pd.to_datetime(b_sample["created_at"])
    created_at = (b_created + pd.to_timedelta(rng.integers(1, 180 * 86400, size=n), unit="s")).dt.strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    df = pd.DataFrame(
        {
            "story_id": story_ids,
            "tenant_id": b_sample["tenant_id"].to_numpy(),
            "story_type": story_types,
            "story_text": texts,
            "language": langs,
            "tone": tones,
            "approved_flag": approved,
            "consent_reference": consent_ref,
            "created_at": created_at,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["brand_stories"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "brand_stories.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
