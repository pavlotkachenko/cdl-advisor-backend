# CDL Advisor Backend

FastAPI backend for the CDL Advisor application - a legal services platform for commercial driver's license (CDL) violations.

## Live Deployment

**API:** https://app-guxzxcvy.fly.dev/  
**Docs:** https://app-guxzxcvy.fly.dev/docs

## Features

- **Authentication** - JWT-based login with client/attorney roles
- **Client Dashboard** - Case status, next steps, documents, messages, billing/invoices
- **Blog** - Posts with pagination, search, categories, featured/related posts
- **Content** - Practice areas, testimonials, case results, office locations, homepage, about, how-it-works
- **Forms** - Contact form, free case review with file upload

## Tech Stack

- Python 3.12 + FastAPI
- SQLite with persistent storage
- JWT authentication
- Poetry for dependency management

## Setup

```bash
poetry install
poetry run fastapi dev app/main.py
```

## Test Credentials

- **Client:** john.doe@email.com / client123
- **Attorney:** john.smith@cdladvisor.com / attorney123

## API Endpoints

### Auth
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Current user profile

### Dashboard (authenticated)
- `GET /api/dashboard/overview` - Full dashboard overview
- `GET /api/dashboard/case` - Case details
- `GET /api/dashboard/steps` - Next steps
- `PATCH /api/dashboard/steps/{id}` - Toggle step
- `GET /api/dashboard/documents` - Documents list
- `POST /api/dashboard/documents` - Upload document
- `DELETE /api/dashboard/documents/{id}` - Delete document
- `GET /api/dashboard/messages` - Messages
- `POST /api/dashboard/messages` - Send message
- `GET /api/dashboard/invoices` - Invoices

### Blog
- `GET /api/blog/posts` - Posts (pagination, search, category filter)
- `GET /api/blog/posts/{slug}` - Single post
- `GET /api/blog/categories` - Categories
- `GET /api/blog/featured` - Featured posts
- `GET /api/blog/related/{slug}` - Related posts

### Content
- `GET /api/practice-areas` - Practice areas
- `GET /api/practice-areas/{slug}` - Practice area detail
- `GET /api/testimonials` - Testimonials
- `GET /api/results` - Case results
- `GET /api/locations` - Office locations
- `GET /api/homepage` - Homepage data
- `GET /api/about` - About page
- `GET /api/how-it-works` - How it works

### Forms
- `POST /api/contact` - Contact form
- `POST /api/case-review` - Case review (multipart)
- `POST /api/case-review/json` - Case review (JSON)
