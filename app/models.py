from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from decimal import Decimal
from enum import Enum


# Enums for type safety
class SubscriptionTier(str, Enum):
    FREE = "free"
    PREMIUM = "premium"
    PRO = "pro"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    TRIAL = "trial"


class LinkTheme(str, Enum):
    MINIMAL = "minimal"
    GLASSMORPHISM = "glassmorphism"
    NEON = "neon"
    GRADIENT = "gradient"
    MODERN = "modern"


class ClickSource(str, Enum):
    DIRECT = "direct"
    SOCIAL = "social"
    SEARCH = "search"
    REFERRAL = "referral"
    OTHER = "other"


# Persistent models (stored in database)
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, max_length=50, regex=r"^[a-zA-Z0-9_]{3,50}$")
    email: str = Field(unique=True, max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    password_hash: str = Field(max_length=255)
    full_name: str = Field(max_length=100)
    bio: str = Field(default="", max_length=500)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    subscription_tier: SubscriptionTier = Field(default=SubscriptionTier.FREE)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = Field(default=None)

    # Relationships
    profile: Optional["UserProfile"] = Relationship(back_populates="user")
    links: List["Link"] = Relationship(back_populates="user")
    subscriptions: List["Subscription"] = Relationship(back_populates="user")
    analytics: List["LinkAnalytics"] = Relationship(back_populates="user")


class UserProfile(SQLModel, table=True):
    __tablename__ = "user_profiles"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True)
    display_name: str = Field(max_length=100)
    page_title: str = Field(default="My Links", max_length=100)
    page_description: str = Field(default="", max_length=300)
    custom_url: Optional[str] = Field(default=None, unique=True, max_length=50, regex=r"^[a-zA-Z0-9_-]{3,50}$")
    theme: LinkTheme = Field(default=LinkTheme.GLASSMORPHISM)
    background_color: str = Field(default="#1a1a2e", max_length=7)
    accent_color: str = Field(default="#00d4ff", max_length=7)
    font_family: str = Field(default="Inter", max_length=50)
    dark_mode: bool = Field(default=True)
    show_profile_picture: bool = Field(default=True)
    show_bio: bool = Field(default=True)
    custom_css: str = Field(default="", max_length=5000)
    seo_settings: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    social_links: Dict[str, str] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="profile")


class Link(SQLModel, table=True):
    __tablename__ = "links"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    title: str = Field(max_length=100)
    url: str = Field(max_length=2000)
    description: str = Field(default="", max_length=200)
    icon: Optional[str] = Field(default=None, max_length=50)  # Icon name or emoji
    icon_url: Optional[str] = Field(default=None, max_length=500)  # Custom icon URL
    thumbnail_url: Optional[str] = Field(default=None, max_length=500)
    is_active: bool = Field(default=True)
    is_featured: bool = Field(default=False)
    sort_order: int = Field(default=0)
    click_count: int = Field(default=0)
    button_style: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))  # Custom styling
    animation_type: str = Field(default="hover-scale", max_length=50)
    show_thumbnail: bool = Field(default=False)
    utm_parameters: Dict[str, str] = Field(default={}, sa_column=Column(JSON))
    scheduled_start: Optional[datetime] = Field(default=None)
    scheduled_end: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="links")
    clicks: List["LinkClick"] = Relationship(back_populates="link")


class LinkClick(SQLModel, table=True):
    __tablename__ = "link_clicks"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    link_id: int = Field(foreign_key="links.id")
    user_id: int = Field(foreign_key="users.id")
    ip_address: str = Field(max_length=45)  # IPv6 support
    user_agent: str = Field(default="", max_length=500)
    referrer: Optional[str] = Field(default=None, max_length=500)
    country: Optional[str] = Field(default=None, max_length=2)  # ISO country code
    city: Optional[str] = Field(default=None, max_length=100)
    device_type: Optional[str] = Field(default=None, max_length=50)
    browser: Optional[str] = Field(default=None, max_length=50)
    os: Optional[str] = Field(default=None, max_length=50)
    source: ClickSource = Field(default=ClickSource.DIRECT)
    clicked_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    link: Link = Relationship(back_populates="clicks")
    user: User = Relationship(back_populates="analytics")


class Subscription(SQLModel, table=True):
    __tablename__ = "subscriptions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    tier: SubscriptionTier = Field(default=SubscriptionTier.FREE)
    status: SubscriptionStatus = Field(default=SubscriptionStatus.ACTIVE)
    stripe_subscription_id: Optional[str] = Field(default=None, unique=True, max_length=100)
    stripe_customer_id: Optional[str] = Field(default=None, max_length=100)
    current_period_start: datetime = Field(default_factory=datetime.utcnow)
    current_period_end: datetime = Field(default_factory=datetime.utcnow)
    trial_end: Optional[datetime] = Field(default=None)
    cancelled_at: Optional[datetime] = Field(default=None)
    price_amount: Decimal = Field(default=Decimal("0"), decimal_places=2)
    price_currency: str = Field(default="USD", max_length=3)
    billing_interval: str = Field(default="month", max_length=10)  # month, year
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="subscriptions")
    payments: List["Payment"] = Relationship(back_populates="subscription")


class Payment(SQLModel, table=True):
    __tablename__ = "payments"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    subscription_id: int = Field(foreign_key="subscriptions.id")
    stripe_payment_intent_id: str = Field(unique=True, max_length=100)
    amount: Decimal = Field(decimal_places=2)
    currency: str = Field(max_length=3)
    status: str = Field(max_length=20)  # succeeded, failed, pending
    description: str = Field(default="", max_length=200)
    receipt_url: Optional[str] = Field(default=None, max_length=500)
    paid_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    subscription: Subscription = Relationship(back_populates="payments")


class LinkAnalytics(SQLModel, table=True):
    __tablename__ = "link_analytics"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    link_id: Optional[int] = Field(default=None, foreign_key="links.id")  # Can be null for overall stats
    date: datetime = Field(default_factory=datetime.utcnow)
    total_clicks: int = Field(default=0)
    unique_clicks: int = Field(default=0)
    click_sources: Dict[str, int] = Field(default={}, sa_column=Column(JSON))
    top_countries: Dict[str, int] = Field(default={}, sa_column=Column(JSON))
    device_breakdown: Dict[str, int] = Field(default={}, sa_column=Column(JSON))
    browser_breakdown: Dict[str, int] = Field(default={}, sa_column=Column(JSON))
    hourly_distribution: Dict[str, int] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="analytics")


class QRCode(SQLModel, table=True):
    __tablename__ = "qr_codes"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    url: str = Field(max_length=2000)  # The bio link URL
    qr_data: str = Field(max_length=5000)  # Base64 encoded QR code image
    format: str = Field(default="PNG", max_length=10)  # PNG, SVG, etc.
    size: int = Field(default=256)  # QR code size in pixels
    style_options: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    download_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas (for validation, forms, API requests/responses)
class UserCreate(SQLModel, table=False):
    username: str = Field(max_length=50, regex=r"^[a-zA-Z0-9_]{3,50}$")
    email: str = Field(max_length=255)
    password: str = Field(min_length=8, max_length=100)
    full_name: str = Field(max_length=100)


class UserLogin(SQLModel, table=False):
    email: str = Field(max_length=255)
    password: str = Field(max_length=100)


class UserUpdate(SQLModel, table=False):
    full_name: Optional[str] = Field(default=None, max_length=100)
    bio: Optional[str] = Field(default=None, max_length=500)
    avatar_url: Optional[str] = Field(default=None, max_length=500)


class UserProfileUpdate(SQLModel, table=False):
    display_name: Optional[str] = Field(default=None, max_length=100)
    page_title: Optional[str] = Field(default=None, max_length=100)
    page_description: Optional[str] = Field(default=None, max_length=300)
    custom_url: Optional[str] = Field(default=None, max_length=50, regex=r"^[a-zA-Z0-9_-]{3,50}$")
    theme: Optional[LinkTheme] = Field(default=None)
    background_color: Optional[str] = Field(default=None, max_length=7)
    accent_color: Optional[str] = Field(default=None, max_length=7)
    font_family: Optional[str] = Field(default=None, max_length=50)
    dark_mode: Optional[bool] = Field(default=None)
    show_profile_picture: Optional[bool] = Field(default=None)
    show_bio: Optional[bool] = Field(default=None)
    custom_css: Optional[str] = Field(default=None, max_length=5000)
    seo_settings: Optional[Dict[str, Any]] = Field(default=None)
    social_links: Optional[Dict[str, str]] = Field(default=None)


class LinkCreate(SQLModel, table=False):
    title: str = Field(max_length=100)
    url: str = Field(max_length=2000)
    description: str = Field(default="", max_length=200)
    icon: Optional[str] = Field(default=None, max_length=50)
    icon_url: Optional[str] = Field(default=None, max_length=500)
    thumbnail_url: Optional[str] = Field(default=None, max_length=500)
    is_featured: bool = Field(default=False)
    button_style: Dict[str, Any] = Field(default={})
    animation_type: str = Field(default="hover-scale", max_length=50)
    show_thumbnail: bool = Field(default=False)
    utm_parameters: Dict[str, str] = Field(default={})
    scheduled_start: Optional[datetime] = Field(default=None)
    scheduled_end: Optional[datetime] = Field(default=None)


class LinkUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=100)
    url: Optional[str] = Field(default=None, max_length=2000)
    description: Optional[str] = Field(default=None, max_length=200)
    icon: Optional[str] = Field(default=None, max_length=50)
    icon_url: Optional[str] = Field(default=None, max_length=500)
    thumbnail_url: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = Field(default=None)
    is_featured: Optional[bool] = Field(default=None)
    button_style: Optional[Dict[str, Any]] = Field(default=None)
    animation_type: Optional[str] = Field(default=None, max_length=50)
    show_thumbnail: Optional[bool] = Field(default=None)
    utm_parameters: Optional[Dict[str, str]] = Field(default=None)
    scheduled_start: Optional[datetime] = Field(default=None)
    scheduled_end: Optional[datetime] = Field(default=None)


class LinkReorder(SQLModel, table=False):
    link_id: int
    new_position: int


class SubscriptionCreate(SQLModel, table=False):
    tier: SubscriptionTier
    stripe_subscription_id: str = Field(max_length=100)
    stripe_customer_id: str = Field(max_length=100)
    current_period_end: datetime
    price_amount: Decimal = Field(decimal_places=2)
    price_currency: str = Field(default="USD", max_length=3)
    billing_interval: str = Field(default="month", max_length=10)


class QRCodeGenerate(SQLModel, table=False):
    url: str = Field(max_length=2000)
    size: int = Field(default=256, ge=64, le=1024)
    format: str = Field(default="PNG", max_length=10)
    style_options: Dict[str, Any] = Field(default={})


class AnalyticsFilter(SQLModel, table=False):
    start_date: Optional[datetime] = Field(default=None)
    end_date: Optional[datetime] = Field(default=None)
    link_id: Optional[int] = Field(default=None)
    source: Optional[ClickSource] = Field(default=None)
    country: Optional[str] = Field(default=None, max_length=2)


class AnalyticsResponse(SQLModel, table=False):
    total_clicks: int
    unique_clicks: int
    click_sources: Dict[str, int]
    top_countries: Dict[str, int]
    device_breakdown: Dict[str, int]
    browser_breakdown: Dict[str, int]
    hourly_distribution: Dict[str, int]
    daily_clicks: List[Dict[str, Any]]
    top_links: List[Dict[str, Any]]
