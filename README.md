# Oshrat AI Cake Designer — MVP

מערכת AI לעיצוב עוגות: לקוח מתאר עוגה בצ'אט (עברית/אנגלית), רואה מפרט חי, מקבל הדמיה פוטוריאליסטית, מנהל גרסאות, מקבל מחיר סופי ושולח הזמנה. אושרת מאשרת/דוחה מדשבורד ניהול והלקוח מקבל מייל.

## Stack

- **Frontend**: HTML / CSS / JavaScript (static, Hebrew RTL)
- **Backend**: Python + Flask + Gunicorn, OpenAI SDK (`gpt-4o` structured outputs, `gpt-image-1`)
- **DB/Storage**: Supabase
- **Email**: SendGrid
- **Deploy**: Railway (monorepo, two environments)

## Repository

```
frontend/   — static site (no secrets!)
backend/    — Flask API
supabase/   — schema.sql (run in Supabase SQL editor)
```

## Local Development

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy ..\.env.example .env    # fill in the values
python app.py                # runs on http://localhost:5000
```

### Frontend

Serve statically, e.g. with VS Code Live Server on port 5500, or:

```bash
cd frontend
python -m http.server 5500
```

`js/api.js` auto-targets `http://localhost:5000` on localhost.

## Supabase Setup (DEV and PROD — two separate projects)

1. Create a Supabase project.
2. Run `supabase/schema.sql` in the SQL editor.
3. Create a **public** Storage bucket named `cake-images`.
4. Create the admin user:
   ```bash
   python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD'))"
   ```
   ```sql
   insert into admin_users (username, password_hash) values ('oshrat', '<hash>');
   ```

## Railway Setup

One project (`oshrat-ai-cakes`) with two environments: `production` (branch `main`) and `dev` (branch `dev`). Each environment has two services:

| Service  | Root Directory | Start Command      | Healthcheck |
|----------|----------------|--------------------|-------------|
| frontend | `/frontend`    | (static site)      | —           |
| backend  | `/backend`     | `gunicorn app:app` | `/health`   |

### Backend environment variables (per environment)

```
APP_ENV=development|production
OPENAI_API_KEY=...
SUPABASE_URL=...
SUPABASE_SERVICE_ROLE_KEY=...
FRONTEND_URL=https://<frontend-domain>     # CORS allowlist, comma-separated
EMAIL_API_KEY=<sendgrid key>
EMAIL_FROM=orders@oshratcakes.co.il
SECRET_KEY=<random long string>
```

After generating the backend domain, set it in the frontend by defining
`window.OSHRAT_API_BASE` (small inline script or edit `js/api.js`).

## Git Workflow

```
feature/* → dev → (Railway DEV, test) → PR dev→main → Railway Production
```

## API Overview

- `POST /api/chat` — conversation turn (returns message, spec, flags, french_word)
- `POST /api/designs/generate` — generate one image, create a version
- `GET /api/designs/{order_id}/versions` · `POST .../versions/{id}/restore`
- `POST /api/pricing/calculate` — hybrid pricing (rules engine / AI agent)
- `POST /api/orders` · `GET /api/orders/{id}`
- `GET /api/gallery`
- `POST /api/admin/login` · `GET /api/admin/orders` · `GET /api/admin/orders/{id}` · `POST .../approve` · `POST .../reject`
- `GET /health`
