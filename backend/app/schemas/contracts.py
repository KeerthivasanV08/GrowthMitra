"""Canonical API request/response schemas shared across backend endpoints and frontend contracts."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

LeadStatus = Literal["new", "contacted", "qualified", "won", "lost"]
LeadTemperature = Literal["hot", "warm", "cold", "unclear"]
ConsentStatus = Literal["granted", "missing", "withdrawn", "expired", "blocked"]
ConsentChannel = Literal["whatsapp", "sms", "email", "call", "in_person"]
Language = Literal["English", "Tamil", "Hindi", "Tanglish", "Hinglish"]


class RegisterRequest(BaseModel):
    email: str
    fullName: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class LeadCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    phone: str = ""
    requirement: str = ""
    source: str = "Manual entry"
    location: str = ""
    language: Language = "English"
    owner: str = "Lakshmi"
    consentStatus: ConsentStatus = "missing"
    consentChannel: ConsentChannel = "whatsapp"
    consentPurpose: str = "Marketing updates"
    budgetRange: str = "Unknown"
    notes: Optional[str] = None


class LeadUpdateRequest(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    requirement: Optional[str] = None
    source: Optional[str] = None
    location: Optional[str] = None
    language: Optional[Language] = None
    status: Optional[LeadStatus] = None
    temperature: Optional[LeadTemperature] = None
    owner: Optional[str] = None
    consentStatus: Optional[ConsentStatus] = None
    budgetRange: Optional[str] = None
    notes: Optional[str] = None


class NoteCreateRequest(BaseModel):
    note: str = Field(min_length=1)


class MessageCreateRequest(BaseModel):
    body: str = Field(min_length=1)
    sender: Literal["owner", "assistant"] = "owner"


class FollowUpActionUpdate(BaseModel):
    action: Literal["continue", "slow_down", "value_only", "pause_ask", "stop_suppress"]


class ConsentUpdateRequest(BaseModel):
    status: ConsentStatus


class PreflightRequest(BaseModel):
    consentStatus: ConsentStatus
    channel: ConsentChannel
    messagesLast7Days: int = Field(default=0, ge=0, le=100)
    hourOfDay: int = Field(default=12, ge=0, le=23)
    suppressed: bool = False
    contactName: Optional[str] = None


class ContentGenerateRequest(BaseModel):
    objective: str = "Drive festive inquiries"
    productId: str = "p-1"
    audience: str = "Local families"
    platform: str = "Instagram & WhatsApp"
    language: Language = "English"
    tone: str = "Warm & artisan-proud"
    format: str = "Caption + WhatsApp Broadcast"
    offerText: Optional[str] = None
    instructions: Optional[str] = None


class ContentUpdateRequest(BaseModel):
    headline: Optional[str] = None
    caption: Optional[str] = None
    approved: Optional[bool] = None


class PlannerPostCreateRequest(BaseModel):
    date: str
    time: str = "10:30"
    platform: Literal["instagram", "facebook", "whatsapp"] = "instagram"
    pillar: Literal["product", "brand_story", "customer_proof", "education", "offer"] = "brand_story"
    angle: str = Field(min_length=2)
    language: Language = "English"
    status: Literal["draft", "approved", "published"] = "draft"
    captionPreview: str = Field(min_length=2)
    verifiedEvent: bool = False


class PlannerPostUpdateRequest(BaseModel):
    date: Optional[str] = None
    time: Optional[str] = None
    pillar: Optional[Literal["product", "brand_story", "customer_proof", "education", "offer"]] = None
    status: Optional[Literal["draft", "approved", "published"]] = None
    captionPreview: Optional[str] = None


class CampaignCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    objective: Literal["generate_enquiries", "increase_sales", "increase_footfall", "reactivate_customers"]
    status: Literal["active", "draft", "completed"] = "active"
    audienceSize: int = Field(ge=0)
    eligible: int = Field(ge=0)
    blocked: int = Field(ge=0)
    missingConsent: int = Field(ge=0)
    budget: float = Field(ge=0)
    spend: float = Field(default=0, ge=0)
    startDate: str
    endDate: str
    channels: List[str] = Field(default_factory=lambda: ["WhatsApp"])
    language: Language = "Tamil"
    holdoutPct: float = Field(default=20, ge=5, le=50)
    treatmentConversions: int = 0
    holdoutConversions: int = 0
    attributedConversions: int = 0
    offlineConversions: int = 0
    liftEstimatePct: Optional[float] = None
    liftCI: Optional[List[float]] = None
    measurementStatus: Literal["sufficient", "insufficient"] = "insufficient"
    variants: List[Dict[str, Any]] = Field(default_factory=list)


class CampaignUpdateRequest(BaseModel):
    status: Optional[Literal["active", "draft", "completed"]] = None
    spend: Optional[float] = None


class ProductCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    category: str = "General"
    price: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)
    approvedClaims: List[str] = Field(default_factory=list)
    prohibitedClaims: List[str] = Field(default_factory=list)
    discountLimitPct: float = Field(default=10, ge=0, le=90)
    minMarginPct: float = Field(default=20, ge=0, le=95)
    active: bool = True


class ProductUpdateRequest(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    approvedClaims: Optional[List[str]] = None
    prohibitedClaims: Optional[List[str]] = None
    discountLimitPct: Optional[float] = None
    minMarginPct: Optional[float] = None
    active: Optional[bool] = None


class BrandUpdateRequest(BaseModel):
    business: Optional[Dict[str, Any]] = None
    extra: Optional[Dict[str, Any]] = None


class BrandStoryCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    summary: str = Field(min_length=5)


class SettingsUpdateRequest(BaseModel):
    business: Optional[Dict[str, Any]] = None
    settings: Optional[Dict[str, Any]] = None


class SaleCreateRequest(BaseModel):
    leadId: str
    campaignId: Optional[str] = None
    amount: float = Field(gt=0)
    attributionMethod: Literal["coupon_code", "click_to_chat", "tracked_number", "upi_ref", "owner_confirmed"] = "owner_confirmed"
