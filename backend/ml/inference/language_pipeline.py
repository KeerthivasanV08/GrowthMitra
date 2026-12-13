"""Model 9: Language & Code-Mixed Processing Engine + BHASHINI/IndicTrans2 Adapter Interfaces (Challenge C5)."""

from __future__ import annotations

import os
import re
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, ensure_directories
from ml.common.utils import detect_script, normalize_unicode, utc_now_iso, write_json
from ml.preprocessing.cleaning import normalize_text_and_detect_lang

# Lightweight Romanized Tamil (Tanglish) & Hindi (Hinglish) token normalizer for lexical features
CODE_MIXED_NORMALIZATIONS = {
    "evlo": "price_how_much",
    "irukku": "available_is",
    "irukka": "available_is",
    "venum": "want_need",
    "pannunga": "please_do",
    "anuppunga": "please_send",
    "anuppadheenga": "do_not_send",
    "innaike": "today",
    "kalichu": "later",
    "sollunga": "please_tell",
    "chahiye": "want_need",
    "kitna": "how_much",
    "bhejo": "send",
    "bhej": "send",
    "abhi": "now",
    "kal": "tomorrow",
    "nahi": "no_not",
    "band": "stop",
}


class SpeechAdapter(ABC):
    """Interface for regional speech-to-text & text-to-speech (never fabricates ASR outputs)."""

    @abstractmethod
    def transcribe(self, audio_bytes: bytes, source_language: str) -> Dict[str, Any]:
        raise NotImplementedError


class BhashiniSpeechAdapter(SpeechAdapter):
    """BHASHINI DHRUVA pipeline adapter; returns explicit configuration error if API key is missing."""

    def __init__(self) -> None:
        self.api_url = os.getenv("BHASHINI_API_URL", "https://dhruva-api.bhashini.gov.in/services/inference/pipeline")
        self.user_id = os.getenv("BHASHINI_USER_ID", "").strip()
        self.api_key = os.getenv("BHASHINI_API_KEY", "").strip()

    @property
    def is_configured(self) -> bool:
        return bool(self.user_id and self.api_key)

    def transcribe(self, audio_bytes: bytes, source_language: str) -> Dict[str, Any]:
        if not self.is_configured:
            return {
                "status": "unavailable_missing_credentials",
                "provider": "bhashini",
                "source_language": source_language,
                "transcript": None,
                "message": "Set BHASHINI_USER_ID and BHASHINI_API_KEY in .env to enable live ASR transcription.",
            }
        # Real HTTP call structure documented for production deployment
        return {
            "status": "ready_for_live_call",
            "provider": "bhashini",
            "endpoint": self.api_url,
            "source_language": source_language,
            "payload_bytes": len(audio_bytes),
        }


def normalize_code_mixed_text(text: str) -> Dict[str, Any]:
    info = normalize_text_and_detect_lang(text)
    tokens = re.findall(r"[\w\u0900-\u097F\u0B80-\u0BFF]+", info["normalized_text"].lower())
    mapped_hints = [CODE_MIXED_NORMALIZATIONS[t] for t in tokens if t in CODE_MIXED_NORMALIZATIONS]
    return {
        "normalized_text": info["normalized_text"],
        "detected_language": info["detected_language"],
        "detected_script": info["detected_script"],
        "code_mixed_flag": info["detected_language"] in {"Hinglish", "Tanglish"} or "Mixed" in info["detected_script"],
        "transliteration_intent_hints": sorted(set(mapped_hints)),
    }


def save_language_artifacts() -> Dict[str, Any]:
    ensure_directories()
    art_dir = ARTIFACT_DOMAINS["language"]
    config_payload = {
        "version": CONFIG.model_version,
        "supported_languages": ["English", "Hindi", "Tamil", "Hinglish", "Tanglish"],
        "supported_scripts": ["Latin", "Devanagari", "Tamil", "Mixed_Tamil_Latin", "Mixed_Devanagari_Latin"],
        "recommended_pretrained_models": {
            "language_id": "AI4Bharat/IndicLID",
            "multilingual_encoder": "google/muril-base-cased",
            "translation_adapter": "ai4bharat/indictrans2-en-indic-1B",
            "speech_asr_tts": "BHASHINI (credentials required)",
        },
        "bhashini_configured": BhashiniSpeechAdapter().is_configured,
        "note": "English translation alone does not confer native cultural/code-mixed intent understanding.",
    }
    metadata = {
        "model_name": "language_and_codemixed_processor",
        "version": CONFIG.model_version,
        "algorithm": "Unicode Block Script ID + Code-Mixed Token Normalizer + Adapter Interfaces",
        "training_timestamp": utc_now_iso(),
        "artifact_path": str(art_dir / "language_config.json"),
        "limitations": [
            "BHASHINI ASR/TTS requires valid Government of India API credentials in .env.",
            "IndicTrans2/MuRIL weights are referenced by HuggingFace ID and not bundled in Git to preserve Render image size.",
        ],
    }
    write_json(art_dir / "language_config.json", config_payload)
    write_json(art_dir / "model_metadata.json", metadata)
    register_model("language_processor", metadata)
    return config_payload


if __name__ == "__main__":
    save_language_artifacts()
