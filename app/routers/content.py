"""Content routes for practice areas, testimonials, results, locations, homepage data."""
from fastapi import APIRouter, HTTPException

from app.database import get_db
from app.schemas import (
    PracticeAreaResponse, TestimonialResponse, ResultResponse,
    LocationResponse, HomepageDataResponse, HomepageStatResponse
)

router = APIRouter(prefix="/api", tags=["content"])


# --- Practice Areas ---
@router.get("/practice-areas", response_model=list[PracticeAreaResponse])
async def list_practice_areas():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM practice_areas ORDER BY sort_order").fetchall()
    return [dict(r) for r in rows]


@router.get("/practice-areas/{slug}", response_model=PracticeAreaResponse)
async def get_practice_area(slug: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM practice_areas WHERE slug = ?", (slug,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Practice area not found")
    return dict(row)


# --- Testimonials ---
@router.get("/testimonials", response_model=list[TestimonialResponse])
async def list_testimonials(featured: bool = False):
    with get_db() as conn:
        if featured:
            rows = conn.execute("SELECT * FROM testimonials WHERE is_featured = 1 ORDER BY id").fetchall()
        else:
            rows = conn.execute("SELECT * FROM testimonials ORDER BY id").fetchall()
    return [dict(r) for r in rows]


# --- Results ---
@router.get("/results", response_model=list[ResultResponse])
async def list_results():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM results ORDER BY sort_order").fetchall()
    return [dict(r) for r in rows]


# --- Locations ---
@router.get("/locations", response_model=list[LocationResponse])
async def list_locations():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM locations ORDER BY sort_order").fetchall()
    return [dict(r) for r in rows]


@router.get("/locations/{location_id}", response_model=LocationResponse)
async def get_location(location_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM locations WHERE id = ?", (location_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Location not found")
    return dict(row)


# --- Homepage ---
@router.get("/homepage", response_model=HomepageDataResponse)
async def get_homepage_data():
    with get_db() as conn:
        stats_rows = conn.execute("SELECT label, value FROM homepage_stats ORDER BY sort_order").fetchall()
        testimonials_rows = conn.execute("SELECT * FROM testimonials WHERE is_featured = 1 ORDER BY id LIMIT 3").fetchall()
        areas_rows = conn.execute("SELECT * FROM practice_areas ORDER BY sort_order LIMIT 8").fetchall()
        results_rows = conn.execute("SELECT * FROM results ORDER BY sort_order LIMIT 6").fetchall()

    return HomepageDataResponse(
        stats=[HomepageStatResponse(**dict(r)) for r in stats_rows],
        featured_testimonials=[dict(r) for r in testimonials_rows],
        practice_areas=[dict(r) for r in areas_rows],
        results_preview=[dict(r) for r in results_rows],
    )


# --- About page data ---
@router.get("/about")
async def get_about():
    return {
        "firm_name": "CDL Advisor",
        "founded": 2005,
        "tagline": "Dedicated CDL defense attorneys protecting commercial drivers since 2005.",
        "description": "CDL Advisor was founded with a single mission: protect the livelihoods of commercial drivers. Our attorneys are former prosecutors who understand traffic law from both sides of the courtroom. We've built a national practice with local expertise in every state.",
        "team": [
            {
                "name": "Sarah Mitchell",
                "title": "Founding Partner & Senior CDL Attorney",
                "bio": "20+ years of CDL defense experience. Former state prosecutor turned CDL advocate. Licensed in 12 states.",
                "initials": "SM"
            },
            {
                "name": "David Chen",
                "title": "Partner & CDL Defense Attorney",
                "bio": "Specializes in HOS violations and regulatory compliance. Former DOT enforcement officer. 15+ years experience.",
                "initials": "DC"
            },
            {
                "name": "Michael Torres",
                "title": "Partner & DUI Defense Specialist",
                "bio": "Expert in DUI/DWI defense for CDL holders. Certified in breathalyzer and field sobriety testing. 18+ years experience.",
                "initials": "MT"
            }
        ],
        "stats": {
            "cases_won": "15,000+",
            "success_rate": "95%",
            "years_experience": "20+",
            "states_covered": "50"
        },
        "values": [
            {"title": "Drivers First", "description": "Every decision we make is guided by what's best for our clients' CDL and career."},
            {"title": "Aggressive Defense", "description": "We don't settle for easy outcomes. We fight every case as if your career depends on it — because it does."},
            {"title": "Transparency", "description": "Clear communication, flat fees when possible, and no surprises. You always know where your case stands."},
            {"title": "Results-Driven", "description": "Our 95% success rate speaks for itself. We measure success by outcomes, not hours billed."}
        ]
    }


# --- How It Works ---
@router.get("/how-it-works")
async def get_how_it_works():
    return {
        "steps": [
            {
                "number": 1,
                "title": "Free Case Review",
                "description": "Submit your ticket online or call us. A CDL-specialist attorney reviews your case within 1 hour and provides a no-obligation assessment.",
                "icon": "📋"
            },
            {
                "number": 2,
                "title": "Strategy & Engagement",
                "description": "If you choose to retain us, we develop a custom defense strategy. You'll get a dedicated attorney, client portal access, and a clear plan of action.",
                "icon": "⚖️"
            },
            {
                "number": 3,
                "title": "We Handle Everything",
                "description": "We manage all court appearances, filings, negotiations, and communications. You stay on the road — we do the fighting.",
                "icon": "🛡️"
            },
            {
                "number": 4,
                "title": "Resolution & Protection",
                "description": "We work to reduce, dismiss, or minimize the impact on your CDL record. 95% of our cases result in favorable outcomes for the driver.",
                "icon": "🏆"
            }
        ],
        "faqs": [
            {
                "question": "How long does the process take?",
                "answer": "Most CDL cases are resolved within 30-90 days, depending on court schedules and complexity. We keep you informed at every step through your client portal."
            },
            {
                "question": "Do I need to appear in court?",
                "answer": "In most cases, no. Your attorney appears on your behalf so you can continue driving. If your presence is required, we'll coordinate well in advance."
            },
            {
                "question": "How much does it cost?",
                "answer": "We offer flat fees for most case types. You'll know the exact cost before you commit. No hourly billing, no hidden fees. Free case review to start."
            },
            {
                "question": "What if I already paid the ticket?",
                "answer": "Contact us immediately. In some jurisdictions, there may still be options to reopen the case or mitigate the damage. The sooner you call, the more options we have."
            },
            {
                "question": "Do you handle cases in all 50 states?",
                "answer": "Yes. We have licensed attorneys and local counsel networks in every state. No matter where you received the ticket, we can represent you."
            }
        ]
    }
