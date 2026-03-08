"""Contact and Case Review form submission routes."""
from fastapi import APIRouter, UploadFile, File, Form
from typing import Optional
import os
import uuid

from app.database import get_db
from app.schemas import ContactSubmission, CaseReviewSubmission

router = APIRouter(prefix="/api", tags=["forms"])

UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "app/uploads")


@router.post("/contact")
async def submit_contact(data: ContactSubmission):
    with get_db() as conn:
        conn.execute(
            "INSERT INTO contact_submissions (first_name, last_name, email, phone, subject, message) VALUES (?, ?, ?, ?, ?, ?)",
            (data.first_name, data.last_name, data.email, data.phone, data.subject, data.message)
        )
    return {"message": "Thank you for contacting us. We'll respond within 1 business day.", "success": True}


@router.post("/case-review")
async def submit_case_review(
    first_name: str = Form(...),
    last_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    state: str = Form(...),
    citation_number: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    ticket_file: Optional[UploadFile] = File(None),
):
    file_path = None
    if ticket_file and ticket_file.filename:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        ext = os.path.splitext(ticket_file.filename)[1]
        file_name = f"{uuid.uuid4().hex}{ext}"
        file_path = os.path.join(UPLOAD_DIR, file_name)
        content = await ticket_file.read()
        with open(file_path, "wb") as f:
            f.write(content)

    with get_db() as conn:
        conn.execute(
            "INSERT INTO case_reviews (first_name, last_name, phone, email, state, citation_number, description, ticket_file_path) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (first_name, last_name, phone, email, state, citation_number, description, file_path)
        )

    return {
        "message": "Case submitted successfully. An attorney will review your case and contact you within 1 hour.",
        "success": True
    }


@router.post("/case-review/json")
async def submit_case_review_json(data: CaseReviewSubmission):
    """JSON-only case review submission (no file upload)."""
    with get_db() as conn:
        conn.execute(
            "INSERT INTO case_reviews (first_name, last_name, phone, email, state, citation_number, description) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (data.first_name, data.last_name, data.phone, data.email, data.state, data.citation_number, data.description)
        )
    return {
        "message": "Case submitted successfully. An attorney will review your case and contact you within 1 hour.",
        "success": True
    }
