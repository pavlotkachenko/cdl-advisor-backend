"""Blog routes."""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.database import get_db
from app.schemas import BlogPostSummary, BlogPostDetail, BlogCategoryResponse

router = APIRouter(prefix="/api/blog", tags=["blog"])


@router.get("/posts", response_model=dict)
async def list_posts(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    category: Optional[str] = None,
    search: Optional[str] = None,
):
    with get_db() as conn:
        base_query = "FROM blog_posts WHERE 1=1"
        params: list = []

        if category:
            base_query += " AND category = ?"
            params.append(category)
        if search:
            base_query += " AND (title LIKE ? OR excerpt LIKE ? OR content LIKE ?)"
            search_term = f"%{search}%"
            params.extend([search_term, search_term, search_term])

        # Count
        count_row = conn.execute(f"SELECT COUNT(*) as total {base_query}", params).fetchone()
        total = count_row["total"]

        # Paginate
        offset = (page - 1) * per_page
        rows = conn.execute(
            f"SELECT id, slug, title, excerpt, category, author_name, author_initials, featured_icon, is_featured, read_time, published_at {base_query} ORDER BY published_at DESC LIMIT ? OFFSET ?",
            params + [per_page, offset]
        ).fetchall()

    return {
        "posts": [dict(r) for r in rows],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page if total > 0 else 1,
    }


@router.get("/posts/{slug}", response_model=BlogPostDetail)
async def get_post(slug: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM blog_posts WHERE slug = ?", (slug,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Blog post not found")
    return dict(row)


@router.get("/categories", response_model=list[BlogCategoryResponse])
async def list_categories():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM blog_categories ORDER BY name").fetchall()
    return [dict(r) for r in rows]


@router.get("/featured", response_model=list[BlogPostSummary])
async def get_featured_posts():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, slug, title, excerpt, category, author_name, author_initials, featured_icon, is_featured, read_time, published_at FROM blog_posts WHERE is_featured = 1 ORDER BY published_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


@router.get("/related/{slug}", response_model=list[BlogPostSummary])
async def get_related_posts(slug: str):
    with get_db() as conn:
        # Get category of current post
        current = conn.execute("SELECT category FROM blog_posts WHERE slug = ?", (slug,)).fetchone()
        if not current:
            raise HTTPException(status_code=404, detail="Post not found")

        rows = conn.execute(
            "SELECT id, slug, title, excerpt, category, author_name, author_initials, featured_icon, is_featured, read_time, published_at FROM blog_posts WHERE slug != ? ORDER BY CASE WHEN category = ? THEN 0 ELSE 1 END, published_at DESC LIMIT 3",
            (slug, current["category"])
        ).fetchall()
    return [dict(r) for r in rows]
