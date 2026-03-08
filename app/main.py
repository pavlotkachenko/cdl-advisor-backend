from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.seed import seed_data
from app.routers import auth, content, blog, forms, dashboard

app = FastAPI(
    title="CDL Advisor API",
    description="Backend API for CDL Advisor - CDL Defense Attorney Website & Client Portal",
    version="1.0.0",
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Include routers
app.include_router(auth.router)
app.include_router(content.router)
app.include_router(blog.router)
app.include_router(forms.router)
app.include_router(dashboard.router)


@app.on_event("startup")
async def startup():
    init_db()
    seed_data()


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {
        "name": "CDL Advisor API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "auth": "/api/auth/login, /api/auth/me",
            "homepage": "/api/homepage",
            "about": "/api/about",
            "how_it_works": "/api/how-it-works",
            "practice_areas": "/api/practice-areas",
            "testimonials": "/api/testimonials",
            "results": "/api/results",
            "locations": "/api/locations",
            "blog": "/api/blog/posts, /api/blog/posts/{slug}, /api/blog/categories, /api/blog/featured",
            "contact": "/api/contact",
            "case_review": "/api/case-review",
            "dashboard": "/api/dashboard/overview, /api/dashboard/case, /api/dashboard/steps, /api/dashboard/documents, /api/dashboard/messages, /api/dashboard/invoices",
        },
        "test_credentials": {
            "client": {"email": "john.doe@email.com", "password": "client123"},
            "attorney": {"email": "john.smith@cdladvisor.com", "password": "attorney123"},
        }
    }
