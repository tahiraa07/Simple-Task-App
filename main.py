"""
Sample FastAPI Task App — 4 pages, single file, Python 3.8+

Run with:
    uvicorn main:app --reload

Pages:
    /          Home
    /tasks     Task list (add / complete / delete)
    /about     About
    /contact   Contact form
"""

from datetime import datetime
from typing import List, Dict

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from jinja2 import Template

app = FastAPI(title="Sample Task App")

# ---------------------------------------------------------------------------
# In-memory "database" (resets when the server restarts)
# ---------------------------------------------------------------------------
tasks: List[Dict] = [
    {"id": 1, "title": "Learn FastAPI basics", "done": True},
    {"id": 2, "title": "Build 4 sample pages", "done": True},
    {"id": 3, "title": "Push the project to GitHub", "done": False},
    {"id": 4, "title": "Celebrate success", "done": False},
]
next_id = 5
messages: List[Dict] = []

# ---------------------------------------------------------------------------
# Shared page layout
# ---------------------------------------------------------------------------
BASE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ title }} · Sample Task App</title>
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        background: #f0f4f8;
        color: #1e293b;
        min-height: 100vh;
    }
    nav {
        background: #0f172a;
        padding: 0 24px;
        display: flex;
        align-items: center;
        gap: 8px;
        height: 60px;
        box-shadow: 0 2px 8px rgba(0,0,0,.15);
    }
    nav .brand {
        color: #38bdf8;
        font-weight: 700;
        font-size: 1.1rem;
        margin-right: auto;
        letter-spacing: .5px;
    }
    nav a {
        color: #cbd5e1;
        text-decoration: none;
        padding: 8px 14px;
        border-radius: 6px;
        font-size: .95rem;
    }
    nav a:hover { background: #1e293b; color: #fff; }
    nav a.active { background: #0284c7; color: #fff; }
    main {
        max-width: 760px;
        margin: 40px auto;
        padding: 0 20px;
    }
    .card {
        background: #fff;
        border-radius: 12px;
        padding: 32px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, .08);
    }
    h1 { font-size: 1.8rem; margin-bottom: 12px; color: #0f172a; }
    p.lead { font-size: 1.05rem; line-height: 1.6; color: #475569; margin-bottom: 20px; }
    .btn {
        display: inline-block;
        background: #0284c7;
        color: #fff;
        padding: 10px 20px;
        border: none;
        border-radius: 8px;
        font-size: .95rem;
        cursor: pointer;
        text-decoration: none;
        transition: background .15s;
    }
    .btn:hover { background: #0369a1; }
    .btn.small { padding: 5px 12px; font-size: .85rem; }
    .btn.danger { background: #dc2626; }
    .btn.danger:hover { background: #b91c1c; }
    .btn.ghost { background: #e2e8f0; color: #334155; }
    .btn.ghost:hover { background: #cbd5e1; }
    footer {
        text-align: center;
        color: #94a3b8;
        font-size: .85rem;
        padding: 30px 0;
    }
</style>
</head>
<body>
<nav>
    <span class="brand">✔ Sample Task App</span>
    <a href="/"        class="{{ 'active' if page == 'home'     else '' }}">Home</a>
    <a href="/tasks"   class="{{ 'active' if page == 'tasks'    else '' }}">Tasks</a>
    <a href="/about"   class="{{ 'active' if page == 'about'    else '' }}">About</a>
    <a href="/contact" class="{{ 'active' if page == 'contact'  else '' }}">Contact</a>
</nav>
<main>
    <div class="card">
        {{ content }}
    </div>
</main>
<footer>Built with FastAPI · {{ year }}</footer>
</body>
</html>
"""


def render(title: str, page: str, content: str) -> HTMLResponse:
    """Render a full page by injecting content into the shared layout."""
    html = Template(BASE).render(
        title=title,
        page=page,
        content=content,
        year=datetime.now().year,
    )
    return HTMLResponse(html)


# ---------------------------------------------------------------------------
# Page 1 — Home
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home():
    content = """
    <h1>Welcome 👋</h1>
    <p class="lead">
        This is a small 4-page sample built with <strong>FastAPI</strong> and
        <strong>Python 3</strong>. It shows navigation between pages, a form,
        and a tiny in-memory task manager — all in a single file.
    </p>
    <p class="lead">
        Start with the <a href="/tasks">Tasks</a> page to add, complete, and
        delete tasks. Everything you need to run it locally is in the README.
    </p>
    <a class="btn" href="/tasks">Go to Tasks →</a>
    """
    return render("Home", "home", content)


# ---------------------------------------------------------------------------
# Page 2 — Tasks
# ---------------------------------------------------------------------------
TASKS_PAGE = """
<h1>My Tasks</h1>
<p class="lead">Tasks are stored in memory, so they reset when the server restarts.</p>

<form method="post" action="/tasks/add" style="display:flex; gap:10px; margin-bottom:24px;">
    <input type="text" name="title" placeholder="What needs to be done?"
           required maxlength="120"
           style="flex:1; padding:10px 14px; border:1px solid #cbd5e1;
                  border-radius:8px; font-size:.95rem; outline:none;">
    <button class="btn" type="submit">Add task</button>
</form>

{% if tasks %}
<ul style="list-style:none;">
    {% for t in tasks %}
    <li style="display:flex; align-items:center; gap:12px; padding:12px 6px;
               border-bottom:1px solid #e2e8f0;">
        <form method="post" action="/tasks/{{ t.id }}/toggle" style="margin:0;">
            <button type="submit" title="Toggle done"
                    style="border:none; background:none; cursor:pointer; font-size:1.1rem;">
                {{ '✅' if t.done else '⬜' }}
            </button>
        </form>
        <span style="flex:1; font-size:1rem;
              {{ 'text-decoration:line-through; color:#94a3b8;' if t.done else '' }}">
            {{ t.title }}
        </span>
        <form method="post" action="/tasks/{{ t.id }}/delete" style="margin:0;">
            <button class="btn small danger" type="submit">Delete</button>
        </form>
    </li>
    {% endfor %}
</ul>
<p style="margin-top:16px; color:#64748b; font-size:.9rem;">
    {{ done_count }} of {{ tasks|length }} tasks completed.
</p>
{% else %}
<p style="color:#64748b;">No tasks yet — add your first one above 🎉</p>
{% endif %}
"""


@app.get("/tasks", response_class=HTMLResponse)
def tasks_page():
    done_count = sum(1 for t in tasks if t["done"])
    html = Template(TASKS_PAGE).render(tasks=tasks, done_count=done_count)
    return render("Tasks", "tasks", html)


@app.post("/tasks/add")
def add_task(title: str = Form(...)):
    global next_id
    title = title.strip()
    if title:
        tasks.append({"id": next_id, "title": title, "done": False})
        next_id += 1
    return RedirectResponse(url="/tasks", status_code=303)


@app.post("/tasks/{task_id}/toggle")
def toggle_task(task_id: int):
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = not t["done"]
            break
    return RedirectResponse(url="/tasks", status_code=303)


@app.post("/tasks/{task_id}/delete")
def delete_task(task_id: int):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return RedirectResponse(url="/tasks", status_code=303)


# ---------------------------------------------------------------------------
# Page 3 — About
# ---------------------------------------------------------------------------
@app.get("/about", response_class=HTMLResponse)
def about():
    content = """
    <h1>About this project</h1>
    <p class="lead">
        A minimal FastAPI sample task application written in a single
        <code>main.py</code> file, designed to run locally in VS Code.
    </p>
    <ul style="line-height:2; color:#475569; padding-left:20px;">
        <li><strong>Framework:</strong> FastAPI</li>
        <li><strong>Language:</strong> Python 3.8+</li>
        <li><strong>Pages:</strong> Home, Tasks, About, Contact (4 pages)</li>
        <li><strong>Templating:</strong> Jinja2 (via <code>fastapi.responses.HTMLResponse</code>)</li>
        <li><strong>Storage:</strong> in-memory Python list (no database needed)</li>
    </ul>
    <p class="lead" style="margin-top:20px;">
        FastAPI also gives you free interactive API docs at
        <a href="/docs">/docs</a> — open it and try the endpoints.
    </p>
    """
    return render("About", "about", content)


# ---------------------------------------------------------------------------
# Page 4 — Contact
# ---------------------------------------------------------------------------
CONTACT_PAGE = """
<h1>Contact</h1>
<p class="lead">Send a message — it is stored in memory and listed below.</p>

<form method="post" action="/contact"
      style="display:flex; flex-direction:column; gap:14px; margin-bottom:28px;">
    <input type="text" name="name" placeholder="Your name" required maxlength="60"
           style="padding:10px 14px; border:1px solid #cbd5e1; border-radius:8px;
                  font-size:.95rem; outline:none;">
    <input type="email" name="email" placeholder="Your email" required maxlength="80"
           style="padding:10px 14px; border:1px solid #cbd5e1; border-radius:8px;
                  font-size:.95rem; outline:none;">
    <textarea name="message" rows="4" placeholder="Your message..." required
              maxlength="500"
              style="padding:10px 14px; border:1px solid #cbd5e1; border-radius:8px;
                     font-size:.95rem; outline:none; resize:vertical;"></textarea>
    <button class="btn" type="submit" style="align-self:flex-start;">Send message</button>
</form>

{% if messages %}
<h2 style="font-size:1.1rem; margin-bottom:12px; color:#0f172a;">Inbox ({{ messages|length }})</h2>
<ul style="list-style:none;">
    {% for m in messages %}
    <li style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px;
               padding:14px; margin-bottom:10px;">
        <div style="font-weight:600;">{{ m.name }}
            <span style="color:#64748b; font-weight:400;">&lt;{{ m.email }}&gt;</span>
        </div>
        <div style="color:#475569; margin-top:6px; line-height:1.5;">{{ m.message }}</div>
    </li>
    {% endfor %}
</ul>
{% endif %}
"""


@app.get("/contact", response_class=HTMLResponse)
def contact_page():
    html = Template(CONTACT_PAGE).render(messages=messages)
    return render("Contact", "contact", html)


@app.post("/contact")
def contact_submit(
    name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...),
):
    messages.insert(0, {"name": name.strip(), "email": email.strip(),
                        "message": message.strip()})
    return RedirectResponse(url="/contact", status_code=303)


# ---------------------------------------------------------------------------
# Run directly with `python main.py` as an alternative to uvicorn CLI
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
