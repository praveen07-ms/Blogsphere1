# BlogSphere – Blog Platform with Comments

BlogSphere is a modern blogging platform where registered users write, publish and manage articles, and readers discover content and discuss it in comments. It is a full-stack **Django + Django REST Framework + MySQL** application with a Bootstrap 5 frontend rendered by Django templates, so the website and the REST API run together from one server.

## Key features
- Registration, login (username **or** email), logout, secure password hashing, duplicate username/email validation
- Profiles with picture, bio and email privacy control; public author pages
- Blog CRUD: drafts & publishing, cover images (with live preview), auto-generated unique slugs, author-only edit/delete
- Comments (add / edit / delete own) plus one-level **replies**, loaded dynamically through the REST API with CSRF-protected `fetch`
- Homepage with hero, featured, popular and latest sections, categories, search and pagination
- Personal dashboard: published/draft/comment/view statistics, recent activity, post management
- Customised Django admin (users, posts, categories, comments, publish/unpublish actions)
- Token + session authenticated REST API with the browsable API enabled
- Responsive blue/purple design, loading / empty / success / error states
- 37 automated tests covering authentication, permissions, blogs, comments and the API

## Technology stack
HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons, Google Fonts · Python 3, Django 5.2, Django REST Framework, PyMySQL · MySQL (MySQL Workbench for management) · VS Code, venv, Git/GitHub

## Architecture
```
BlogSphere/
├── requirements.txt  .env.example  .gitignore  README.md
└── backend/
    ├── manage.py
    ├── config/      settings, root urls, wsgi/asgi (PyMySQL registered in __init__.py)
    ├── accounts/    UserProfile, auth forms/views, auth + profile API
    ├── blogs/       Category, Post, site views, posts/categories API, seed_demo command
    ├── comments/    Comment (with replies), comments API
    ├── dashboard/   user dashboard
    ├── templates/   base.html, home.html, accounts/, blogs/, dashboard/, partials/
    ├── static/      css/style.css, js/main.js, js/comments.js
    └── media/       uploaded posts/ and profiles/ images
```
Database tables: `auth_user`, `accounts_userprofile`, `blogs_category`, `blogs_post`, `comments_comment` (+ Django/DRF tables). Foreign keys: Post→User (CASCADE), Post→Category (SET NULL, so deleting a category keeps its posts), Comment→Post/User (CASCADE), Comment→Comment (replies, CASCADE). Indexes exist on slugs, `(status, published_at)`, `(author, status)`, `views` and `(post, created_at)`.

## Database setup (MySQL Workbench)
1. Open MySQL Workbench, connect to your local server and run:
   ```sql
   CREATE DATABASE blogsphere_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. Django creates all tables through migrations – no manual table creation.

## Installation (Windows, VS Code, PowerShell)
```powershell
# 1. Open the folder in VS Code:  File > Open Folder > BlogSphere   (or:  code .)
# 2. Open a terminal:  Terminal > New Terminal (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked:  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
```
Select the interpreter: `Ctrl+Shift+P` → **Python: Select Interpreter** → choose `.\.venv\Scripts\python.exe`.

## Environment configuration
```powershell
Copy-Item .env.example .env
```
Edit `.env` and set `DB_PASSWORD` (and a long random `DJANGO_SECRET_KEY`). `.env` is git-ignored – never commit it. If you already have a working `.env`, keep it; only make sure it contains the variable names from `.env.example`.

## Running
```powershell
cd backend
python manage.py makemigrations      # "No changes detected" – migrations are included
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo            # default categories (add --with-posts for sample articles)
python manage.py runserver
```
- Website: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/
- API root (browsable): http://127.0.0.1:8000/api/posts/

Do **not** open templates with the VS Code Live Server extension – Django templates must be served by `runserver`, which auto-reloads when you save Python files.

## Admin setup
Log in at `/admin/` with the superuser. Create/edit categories, mark posts **Featured** (shown on the homepage), publish/unpublish posts with the bulk actions, and moderate comments or users.

## REST API
Base URL `http://127.0.0.1:8000/api/`. Authenticate with `Authorization: Token <key>` (from register/login) or a browser session. Reads are public; writes need authentication; edits/deletes need ownership.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register/` | Create account → `{user, token}` (fields: username, email, password, password2) |
| POST | `/login/` | `{username (or email), password}` → `{user, token}` |
| POST | `/logout/` | Revoke token (auth required) |
| GET / PUT / PATCH | `/profile/` | Own profile; supports multipart for `profile_image` |
| GET | `/posts/` | Paginated published posts. Filters: `?search= ?category=<slug\|id> ?author= ?mine=1&status=draft` |
| POST | `/posts/` | Create post (JSON or multipart with `cover_image`) |
| GET | `/posts/<id>/` | Post detail (drafts: author/staff only) |
| PUT / PATCH / DELETE | `/posts/<id>/` | Author (or staff) only |
| GET | `/categories/` | Categories with `post_count` |
| GET / POST | `/posts/<id>/comments/` | Threaded comments / add comment (`parent` = reply) |
| GET / PUT / PATCH / DELETE | `/comments/<id>/` | Edit/delete own comment |

Postman example:
```
POST http://127.0.0.1:8000/api/login/        {"username":"alice","password":"..."}
POST http://127.0.0.1:8000/api/posts/        Header: Authorization: Token <key>
     Body (JSON): {"title":"My first post","content":"At least twenty characters...","status":"published"}
```
Error responses are JSON, e.g. `{"title": ["Title must be at least 5 characters long."]}` (400) or `{"detail": "You do not have permission to perform this action."}` (403).

## Testing
```powershell
cd backend
python manage.py check
python manage.py test
```
Django creates and drops a temporary `test_blogsphere_db`, so the MySQL user needs `CREATE` privilege (root has it).

## Troubleshooting (Windows / MySQL)
| Problem | Fix |
|---|---|
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `Access denied for user 'root'` | Wrong `DB_PASSWORD` in `.env` |
| `Can't connect to MySQL server on '127.0.0.1'` | Start the service: `services.msc` → MySQL80 → Start; check `DB_PORT` |
| `Unknown database 'blogsphere_db'` | Run the `CREATE DATABASE` statement above |
| `RuntimeError: 'cryptography' package is required` | `pip install cryptography` (already in requirements) |
| `ModuleNotFoundError` | Virtual environment not active / wrong interpreter selected |
| Images not displaying | Keep `DJANGO_DEBUG=True` locally (Django serves `/media/` in debug) |
| Admin date filters error about time zones | Not used here; if you add `date_hierarchy`, load MySQL time-zone tables |
| Port 8000 busy | `python manage.py runserver 8080` |

## Screenshots
_Add your screenshots here (e.g. `docs/home.png`, `docs/dashboard.png`, `docs/editor.png`)._

## Future enhancements
Markdown/rich-text editor, likes and bookmarks, tags, follow authors, email verification and password reset, comment moderation, API throttling, Docker and production deployment.
