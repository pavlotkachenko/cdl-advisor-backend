"""Pydantic schemas for request/response models."""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# --- Auth ---
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    role: str


# --- Contact ---
class ContactSubmission(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    subject: Optional[str] = None
    message: Optional[str] = None


# --- Case Review ---
class CaseReviewSubmission(BaseModel):
    first_name: str
    last_name: str
    phone: str
    email: EmailStr
    state: str
    citation_number: Optional[str] = None
    description: Optional[str] = None


# --- Messages ---
class MessageCreate(BaseModel):
    content: str


# --- Case Steps ---
class StepToggle(BaseModel):
    is_done: bool


# --- Blog ---
class BlogListParams(BaseModel):
    page: int = 1
    per_page: int = 10
    category: Optional[str] = None
    search: Optional[str] = None


# --- Practice Area Detail ---
class PracticeAreaResponse(BaseModel):
    id: int
    slug: str
    name: str
    icon: Optional[str]
    short_description: Optional[str]
    long_description: Optional[str]
    penalties: Optional[str]
    defenses: Optional[str]


# --- Testimonial ---
class TestimonialResponse(BaseModel):
    id: int
    client_name: str
    client_title: Optional[str]
    stars: int
    quote: str
    case_type: Optional[str]
    result: Optional[str]
    is_featured: bool


# --- Result ---
class ResultResponse(BaseModel):
    id: int
    case_type: str
    result_text: str
    location: Optional[str]
    icon: Optional[str]


# --- Location ---
class LocationResponse(BaseModel):
    id: int
    name: str
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    zip_code: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    is_headquarters: bool
    lat: Optional[float]
    lng: Optional[float]


# --- Invoice ---
class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    description: Optional[str]
    amount: float
    status: str
    due_date: Optional[str]
    paid_date: Optional[str]


# --- Document ---
class DocumentResponse(BaseModel):
    id: int
    name: str
    file_size: Optional[str]
    is_new: bool
    uploaded_at: Optional[str]


# --- Blog Post ---
class BlogPostSummary(BaseModel):
    id: int
    slug: str
    title: str
    excerpt: Optional[str]
    category: Optional[str]
    author_name: Optional[str]
    author_initials: Optional[str]
    featured_icon: Optional[str]
    is_featured: bool
    read_time: Optional[str]
    published_at: Optional[str]


class BlogPostDetail(BlogPostSummary):
    content: Optional[str]
    author_title: Optional[str]


class BlogCategoryResponse(BaseModel):
    id: int
    name: str
    slug: str
    post_count: int


# --- Case ---
class CaseStatusResponse(BaseModel):
    id: int
    case_number: str
    status: str
    status_label: Optional[str]
    violation: Optional[str]
    jurisdiction: Optional[str]
    next_court_date: Optional[str]
    next_court_time: Optional[str]
    hearing_location: Optional[str]
    progress_percent: int
    current_stage: Optional[str]
    stages: list[str] = ["Intake", "Review", "Filed", "Hearing", "Resolved"]
    attorney_name: Optional[str] = None


class CaseStepResponse(BaseModel):
    id: int
    icon: Optional[str]
    title: str
    description: Optional[str]
    due_date: Optional[str]
    is_done: bool


class MessageResponse(BaseModel):
    id: int
    sender_type: str
    sender_name: Optional[str]
    content: str
    created_at: Optional[str]


# --- Homepage ---
class HomepageStatResponse(BaseModel):
    label: str
    value: str


class HomepageDataResponse(BaseModel):
    stats: list[HomepageStatResponse]
    featured_testimonials: list[TestimonialResponse]
    practice_areas: list[PracticeAreaResponse]
    results_preview: list[ResultResponse]
