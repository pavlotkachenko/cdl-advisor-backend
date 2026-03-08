"""Client dashboard routes - case status, steps, documents, messages, billing."""
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import Optional
import os
import uuid

from app.database import get_db
from app.auth import require_auth
from app.schemas import (
    CaseStatusResponse, CaseStepResponse, StepToggle,
    DocumentResponse, MessageCreate, MessageResponse, InvoiceResponse
)

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "app/uploads")


# --- Case Status ---
@router.get("/case", response_model=CaseStatusResponse)
async def get_case_status(user: dict = Depends(require_auth)):
    with get_db() as conn:
        row = conn.execute(
            """SELECT c.*, u.first_name || ' ' || u.last_name || ', Esq.' as attorney_name
               FROM cases c LEFT JOIN users u ON c.attorney_id = u.id
               WHERE c.client_id = ? ORDER BY c.created_at DESC LIMIT 1""",
            (user["id"],)
        ).fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="No active case found")

    data = dict(row)
    data["stages"] = ["Intake", "Review", "Filed", "Hearing", "Resolved"]
    return data


@router.get("/case/all")
async def get_all_cases(user: dict = Depends(require_auth)):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT c.*, u.first_name || ' ' || u.last_name || ', Esq.' as attorney_name
               FROM cases c LEFT JOIN users u ON c.attorney_id = u.id
               WHERE c.client_id = ? ORDER BY c.created_at DESC""",
            (user["id"],)
        ).fetchall()
    cases = []
    for r in rows:
        d = dict(r)
        d["stages"] = ["Intake", "Review", "Filed", "Hearing", "Resolved"]
        cases.append(d)
    return cases


# --- Next Steps ---
@router.get("/steps", response_model=list[CaseStepResponse])
async def get_case_steps(user: dict = Depends(require_auth)):
    with get_db() as conn:
        case = conn.execute("SELECT id FROM cases WHERE client_id = ? ORDER BY created_at DESC LIMIT 1", (user["id"],)).fetchone()
        if not case:
            return []
        rows = conn.execute("SELECT * FROM case_steps WHERE case_id = ? ORDER BY sort_order", (case["id"],)).fetchall()
    return [dict(r) for r in rows]


@router.patch("/steps/{step_id}", response_model=CaseStepResponse)
async def toggle_step(step_id: int, data: StepToggle, user: dict = Depends(require_auth)):
    with get_db() as conn:
        # Verify ownership
        step = conn.execute(
            """SELECT cs.* FROM case_steps cs
               JOIN cases c ON cs.case_id = c.id
               WHERE cs.id = ? AND c.client_id = ?""",
            (step_id, user["id"])
        ).fetchone()
        if not step:
            raise HTTPException(status_code=404, detail="Step not found")

        conn.execute("UPDATE case_steps SET is_done = ? WHERE id = ?", (1 if data.is_done else 0, step_id))
        updated = conn.execute("SELECT * FROM case_steps WHERE id = ?", (step_id,)).fetchone()
    return dict(updated)


# --- Documents ---
@router.get("/documents", response_model=list[DocumentResponse])
async def list_documents(user: dict = Depends(require_auth)):
    with get_db() as conn:
        case = conn.execute("SELECT id FROM cases WHERE client_id = ? ORDER BY created_at DESC LIMIT 1", (user["id"],)).fetchone()
        if not case:
            return []
        rows = conn.execute("SELECT * FROM documents WHERE case_id = ? ORDER BY uploaded_at DESC", (case["id"],)).fetchall()
    return [dict(r) for r in rows]


@router.post("/documents", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...), user: dict = Depends(require_auth)):
    with get_db() as conn:
        case = conn.execute("SELECT id FROM cases WHERE client_id = ? ORDER BY created_at DESC LIMIT 1", (user["id"],)).fetchone()
        if not case:
            raise HTTPException(status_code=404, detail="No active case found")

        os.makedirs(UPLOAD_DIR, exist_ok=True)
        ext = os.path.splitext(file.filename)[1] if file.filename else ""
        stored_name = f"{uuid.uuid4().hex}{ext}"
        file_path = os.path.join(UPLOAD_DIR, stored_name)

        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        size_kb = len(content) / 1024
        if size_kb > 1024:
            size_str = f"{size_kb / 1024:.1f} MB"
        else:
            size_str = f"{int(size_kb)} KB"

        conn.execute(
            "INSERT INTO documents (case_id, name, file_path, file_size, is_new) VALUES (?, ?, ?, ?, 1)",
            (case["id"], file.filename or stored_name, file_path, size_str)
        )
        doc_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()

    return dict(row)


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: int, user: dict = Depends(require_auth)):
    with get_db() as conn:
        doc = conn.execute(
            """SELECT d.* FROM documents d
               JOIN cases c ON d.case_id = c.id
               WHERE d.id = ? AND c.client_id = ?""",
            (doc_id, user["id"])
        ).fetchone()
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        # Try to delete file
        if doc["file_path"] and os.path.exists(doc["file_path"]):
            os.remove(doc["file_path"])

        conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    return {"message": "Document deleted", "success": True}


# --- Messages ---
@router.get("/messages", response_model=list[MessageResponse])
async def list_messages(user: dict = Depends(require_auth)):
    with get_db() as conn:
        case = conn.execute("SELECT id FROM cases WHERE client_id = ? ORDER BY created_at DESC LIMIT 1", (user["id"],)).fetchone()
        if not case:
            return []
        rows = conn.execute("SELECT * FROM messages WHERE case_id = ? ORDER BY created_at ASC", (case["id"],)).fetchall()
    return [dict(r) for r in rows]


@router.post("/messages", response_model=MessageResponse)
async def send_message(data: MessageCreate, user: dict = Depends(require_auth)):
    with get_db() as conn:
        case = conn.execute("SELECT id FROM cases WHERE client_id = ? ORDER BY created_at DESC LIMIT 1", (user["id"],)).fetchone()
        if not case:
            raise HTTPException(status_code=404, detail="No active case found")

        sender_name = f"{user['first_name']} {user['last_name']}"
        conn.execute(
            "INSERT INTO messages (case_id, sender_id, sender_type, sender_name, content) VALUES (?, ?, 'client', ?, ?)",
            (case["id"], user["id"], sender_name, data.content)
        )
        msg_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()

    return dict(row)


# --- Billing / Invoices ---
@router.get("/invoices", response_model=list[InvoiceResponse])
async def list_invoices(user: dict = Depends(require_auth)):
    with get_db() as conn:
        case = conn.execute("SELECT id FROM cases WHERE client_id = ? ORDER BY created_at DESC LIMIT 1", (user["id"],)).fetchone()
        if not case:
            return []
        rows = conn.execute("SELECT * FROM invoices WHERE case_id = ? ORDER BY created_at DESC", (case["id"],)).fetchall()
    return [dict(r) for r in rows]


@router.get("/invoices/summary")
async def get_billing_summary(user: dict = Depends(require_auth)):
    with get_db() as conn:
        case = conn.execute("SELECT id FROM cases WHERE client_id = ? ORDER BY created_at DESC LIMIT 1", (user["id"],)).fetchone()
        if not case:
            return {"outstanding_balance": 0, "total_paid": 0}

        outstanding = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM invoices WHERE case_id = ? AND status = 'due'",
            (case["id"],)
        ).fetchone()
        paid = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM invoices WHERE case_id = ? AND status = 'paid'",
            (case["id"],)
        ).fetchone()

    return {
        "outstanding_balance": outstanding["total"],
        "total_paid": paid["total"]
    }


# --- Full Dashboard Overview ---
@router.get("/overview")
async def get_dashboard_overview(user: dict = Depends(require_auth)):
    """Single endpoint returning all dashboard data for the overview tab."""
    with get_db() as conn:
        case = conn.execute(
            """SELECT c.*, u.first_name || ' ' || u.last_name || ', Esq.' as attorney_name
               FROM cases c LEFT JOIN users u ON c.attorney_id = u.id
               WHERE c.client_id = ? ORDER BY c.created_at DESC LIMIT 1""",
            (user["id"],)
        ).fetchone()

        if not case:
            raise HTTPException(status_code=404, detail="No active case found")

        case_data = dict(case)
        case_data["stages"] = ["Intake", "Review", "Filed", "Hearing", "Resolved"]
        case_id = case_data["id"]

        steps = conn.execute("SELECT * FROM case_steps WHERE case_id = ? ORDER BY sort_order", (case_id,)).fetchall()
        documents = conn.execute("SELECT * FROM documents WHERE case_id = ? ORDER BY uploaded_at DESC", (case_id,)).fetchall()
        messages = conn.execute("SELECT * FROM messages WHERE case_id = ? ORDER BY created_at ASC", (case_id,)).fetchall()
        invoices = conn.execute("SELECT * FROM invoices WHERE case_id = ? ORDER BY created_at DESC", (case_id,)).fetchall()

        outstanding = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM invoices WHERE case_id = ? AND status = 'due'",
            (case_id,)
        ).fetchone()

    return {
        "case": case_data,
        "steps": [dict(r) for r in steps],
        "documents": [dict(r) for r in documents],
        "messages": [dict(r) for r in messages],
        "invoices": [dict(r) for r in invoices],
        "outstanding_balance": outstanding["total"],
        "user": {
            "id": user["id"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "email": user["email"],
            "role": user["role"]
        }
    }
