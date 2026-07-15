# server.py — Tech Vertex backend, pure Python standard library (http.server + sqlite3)
import json
import os
import re
import secrets
import mimetypes
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote

from db import get_connection, init_db, hash_password

PORT = int(os.environ.get("PORT", 4000))
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
SESSION_TTL = timedelta(hours=8)

MIME_OVERRIDES = {
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".html": "text/html; charset=utf-8",
}

# ---------- helpers ----------


def now_iso():
    return datetime.utcnow().isoformat()


def parse_json_field(row, fields):
    d = dict(row)
    for f in fields:
        if d.get(f) is not None:
            try:
                d[f] = json.loads(d[f])
            except (TypeError, json.JSONDecodeError):
                pass
    return d


def valid_email(email):
    return bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email or ""))


def get_session_user(conn, auth_header):
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    token = auth_header[7:]
    row = conn.execute("SELECT * FROM sessions WHERE token = ?", (token,)).fetchone()
    if not row:
        return None
    if datetime.fromisoformat(row["expires_at"]) < datetime.utcnow():
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        return None
    return row["username"]


# ---------- route registry ----------
# Each route: (method, compiled_regex, param_names, handler)
ROUTES = []


def route(method, pattern):
    param_names = re.findall(r":([a-zA-Z]+)", pattern)
    regex_pattern = "^" + re.sub(r":[a-zA-Z]+", r"([^/]+)", pattern) + "$"
    regex = re.compile(regex_pattern)

    def decorator(fn):
        ROUTES.append((method, regex, param_names, fn))
        return fn

    return decorator


# ---- Public read endpoints ----

@route("GET", "/api/services")
def get_services(ctx):
    rows = ctx.conn.execute("SELECT * FROM services ORDER BY sort_order").fetchall()
    return 200, [parse_json_field(r, ["items"]) for r in rows]


@route("GET", "/api/portfolio")
def get_portfolio(ctx):
    rows = ctx.conn.execute("SELECT * FROM portfolio ORDER BY sort_order").fetchall()
    return 200, [dict(r) for r in rows]


@route("GET", "/api/testimonials")
def get_testimonials(ctx):
    rows = ctx.conn.execute("SELECT * FROM testimonials ORDER BY sort_order").fetchall()
    return 200, [dict(r) for r in rows]


@route("GET", "/api/pricing")
def get_pricing(ctx):
    rows = ctx.conn.execute("SELECT * FROM pricing_plans ORDER BY sort_order").fetchall()
    return 200, [parse_json_field(r, ["features"]) for r in rows]


@route("GET", "/api/blog")
def get_blog(ctx):
    rows = ctx.conn.execute(
        "SELECT id, title, slug, category, excerpt, author, read_minutes, published_at, tags "
        "FROM blog_posts ORDER BY published_at DESC"
    ).fetchall()
    return 200, [parse_json_field(r, ["tags"]) for r in rows]


@route("GET", "/api/blog/:slug")
def get_blog_post(ctx, slug):
    row = ctx.conn.execute("SELECT * FROM blog_posts WHERE slug = ?", (slug,)).fetchone()
    if not row:
        return 404, {"error": "Post not found."}
    return 200, parse_json_field(row, ["tags"])


@route("GET", "/api/team")
def get_team(ctx):
    rows = ctx.conn.execute("SELECT * FROM team_members ORDER BY sort_order").fetchall()
    return 200, [dict(r) for r in rows]


@route("GET", "/api/careers")
def get_careers(ctx):
    rows = ctx.conn.execute("SELECT * FROM careers WHERE is_open = 1").fetchall()
    return 200, [dict(r) for r in rows]


@route("GET", "/api/stats")
def get_stats(ctx):
    rows = ctx.conn.execute("SELECT * FROM site_stats").fetchall()
    return 200, [dict(r) for r in rows]


# ---- Public write endpoints ----

@route("POST", "/api/contact")
def post_contact(ctx):
    b = ctx.body
    name, email, message = b.get("name"), b.get("email"), b.get("message")
    if not name or not email or not message:
        return 400, {"error": "Name, email and message are required."}
    if not valid_email(email):
        return 400, {"error": "Enter a valid email address."}
    ctx.conn.execute(
        "INSERT INTO messages (name, email, phone, subject, message, created_at) VALUES (?,?,?,?,?,?)",
        (name, email, b.get("phone", ""), b.get("subject", "General enquiry"), message, now_iso()),
    )
    ctx.conn.commit()
    return 201, {"ok": True, "message": "Thanks — we will reply within one business day."}


@route("POST", "/api/newsletter")
def post_newsletter(ctx):
    email = ctx.body.get("email")
    if not valid_email(email):
        return 400, {"error": "Enter a valid email address."}
    try:
        ctx.conn.execute(
            "INSERT INTO newsletter_subscribers (email, created_at) VALUES (?,?)", (email, now_iso())
        )
        ctx.conn.commit()
        return 201, {"ok": True, "message": "Subscribed."}
    except Exception:
        return 200, {"ok": True, "message": "You are already subscribed."}


@route("POST", "/api/careers/:id/apply")
def post_apply(ctx, career_id):
    name, email = ctx.body.get("name"), ctx.body.get("email")
    if not name or not email:
        return 400, {"error": "Name and email are required."}
    ctx.conn.execute(
        "INSERT INTO job_applications (career_id, name, email, cover_note, created_at) VALUES (?,?,?,?,?)",
        (int(career_id), name, email, ctx.body.get("cover_note", ""), now_iso()),
    )
    ctx.conn.commit()
    return 201, {"ok": True, "message": "Application received. We will be in touch."}


# ---- Admin auth ----

@route("POST", "/api/admin/login")
def admin_login(ctx):
    username, password = ctx.body.get("username", ""), ctx.body.get("password", "")
    user = ctx.conn.execute("SELECT * FROM admin_users WHERE username = ?", (username,)).fetchone()
    if not user:
        return 401, {"error": "Invalid credentials."}
    if hash_password(password, user["salt"]) != user["password_hash"]:
        return 401, {"error": "Invalid credentials."}
    token = secrets.token_hex(32)
    created = datetime.utcnow()
    expires = created + SESSION_TTL
    ctx.conn.execute(
        "INSERT INTO sessions (token, username, created_at, expires_at) VALUES (?,?,?,?)",
        (token, user["username"], created.isoformat(), expires.isoformat()),
    )
    ctx.conn.commit()
    return 200, {"token": token, "username": user["username"], "expires_at": expires.isoformat()}


@route("POST", "/api/admin/logout")
def admin_logout(ctx):
    auth = ctx.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        ctx.conn.execute("DELETE FROM sessions WHERE token = ?", (auth[7:],))
        ctx.conn.commit()
    return 200, {"ok": True}


@route("GET", "/api/admin/me")
def admin_me(ctx):
    user = get_session_user(ctx.conn, ctx.headers.get("Authorization"))
    if not user:
        return 401, {"error": "Unauthorized. Please log in again."}
    return 200, {"username": user}


def require_auth(ctx):
    return get_session_user(ctx.conn, ctx.headers.get("Authorization"))


# ---- Admin protected read-only data ----

@route("GET", "/api/admin/messages")
def admin_get_messages(ctx):
    if not require_auth(ctx):
        return 401, {"error": "Unauthorized. Please log in again."}
    rows = ctx.conn.execute("SELECT * FROM messages ORDER BY created_at DESC").fetchall()
    return 200, [dict(r) for r in rows]


@route("PUT", "/api/admin/messages/:id")
def admin_update_message(ctx, mid):
    if not require_auth(ctx):
        return 401, {"error": "Unauthorized. Please log in again."}
    ctx.conn.execute(
        "UPDATE messages SET status = ? WHERE id = ?", (ctx.body.get("status", "new"), int(mid))
    )
    ctx.conn.commit()
    return 200, {"ok": True}


@route("DELETE", "/api/admin/messages/:id")
def admin_delete_message(ctx, mid):
    if not require_auth(ctx):
        return 401, {"error": "Unauthorized. Please log in again."}
    ctx.conn.execute("DELETE FROM messages WHERE id = ?", (int(mid),))
    ctx.conn.commit()
    return 200, {"ok": True}


@route("GET", "/api/admin/applications")
def admin_get_applications(ctx):
    if not require_auth(ctx):
        return 401, {"error": "Unauthorized. Please log in again."}
    rows = ctx.conn.execute(
        "SELECT ja.*, c.title AS job_title FROM job_applications ja "
        "LEFT JOIN careers c ON c.id = ja.career_id ORDER BY ja.created_at DESC"
    ).fetchall()
    return 200, [dict(r) for r in rows]


@route("GET", "/api/admin/subscribers")
def admin_get_subscribers(ctx):
    if not require_auth(ctx):
        return 401, {"error": "Unauthorized. Please log in again."}
    rows = ctx.conn.execute("SELECT * FROM newsletter_subscribers ORDER BY created_at DESC").fetchall()
    return 200, [dict(r) for r in rows]


# ---- Generic admin CRUD factory ----

def register_admin_crud(resource, table, json_fields=None):
    json_fields = json_fields or []

    @route("POST", f"/api/admin/{resource}")
    def create(ctx, __table=table, __fields=json_fields):
        if not require_auth(ctx):
            return 401, {"error": "Unauthorized. Please log in again."}
        body = dict(ctx.body)
        for f in __fields:
            if f in body:
                body[f] = json.dumps(body[f])
        keys = list(body.keys())
        if not keys:
            return 400, {"error": "No fields provided."}
        sql = f"INSERT INTO {__table} ({','.join(keys)}) VALUES ({','.join(['?']*len(keys))})"
        cur = ctx.conn.execute(sql, [body[k] for k in keys])
        ctx.conn.commit()
        return 201, {"ok": True, "id": cur.lastrowid}

    @route("PUT", f"/api/admin/{resource}/:id")
    def update(ctx, rid, __table=table, __fields=json_fields):
        if not require_auth(ctx):
            return 401, {"error": "Unauthorized. Please log in again."}
        body = dict(ctx.body)
        for f in __fields:
            if f in body:
                body[f] = json.dumps(body[f])
        keys = list(body.keys())
        if not keys:
            return 400, {"error": "No fields provided."}
        sql = f"UPDATE {__table} SET {','.join(f'{k} = ?' for k in keys)} WHERE id = ?"
        ctx.conn.execute(sql, [body[k] for k in keys] + [int(rid)])
        ctx.conn.commit()
        return 200, {"ok": True}

    @route("DELETE", f"/api/admin/{resource}/:id")
    def delete(ctx, rid, __table=table):
        if not require_auth(ctx):
            return 401, {"error": "Unauthorized. Please log in again."}
        ctx.conn.execute(f"DELETE FROM {__table} WHERE id = ?", (int(rid),))
        ctx.conn.commit()
        return 200, {"ok": True}


register_admin_crud("portfolio", "portfolio")
register_admin_crud("testimonials", "testimonials")
register_admin_crud("pricing", "pricing_plans", ["features"])
register_admin_crud("blog", "blog_posts", ["tags"])
register_admin_crud("services", "services", ["items"])
register_admin_crud("team", "team_members")
register_admin_crud("careers", "careers")


# ---------- request context ----------

class Ctx:
    def __init__(self, conn, headers, body):
        self.conn = conn
        self.headers = headers
        self.body = body


# ---------- HTTP handler ----------

class Handler(BaseHTTPRequestHandler):
    server_version = "TechVertex/1.0"

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} - {fmt % args}")

    def _send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, url_path):
        if url_path == "/":
            url_path = "/index.html"
        safe_path = os.path.normpath(unquote(url_path)).lstrip("/\\")
        file_path = os.path.join(FRONTEND_DIR, safe_path)

        if not os.path.abspath(file_path).startswith(FRONTEND_DIR):
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"Forbidden")
            return

        if not os.path.isfile(file_path):
            alt = file_path + ".html"
            if os.path.isfile(alt):
                file_path = alt
            else:
                self.send_response(404)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b'<h1>404</h1><p>Page not found. <a href="/">Go home</a></p>')
                return

        ext = os.path.splitext(file_path)[1]
        content_type = MIME_OVERRIDES.get(ext) or mimetypes.guess_type(file_path)[0] or "application/octet-stream"
        with open(file_path, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length == 0:
            return {}
        raw = self.rfile.read(min(length, 1_000_000))
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {}

    def _dispatch(self, method):
        parsed = urlparse(self.path)
        url_path = parsed.path

        if not url_path.startswith("/api/"):
            self._serve_static(url_path)
            return

        body = self._read_body() if method in ("POST", "PUT", "DELETE") else {}
        conn = get_connection()
        ctx = Ctx(conn, self.headers, body)

        try:
            for r_method, regex, param_names, fn in ROUTES:
                if r_method != method:
                    continue
                match = regex.match(url_path)
                if match:
                    try:
                        status, data = fn(ctx, *match.groups())
                    except Exception as e:
                        print("Handler error:", e)
                        status, data = 500, {"error": "Server error."}
                    self._send_json(status, data)
                    return
            self._send_json(404, {"error": "Not found."})
        finally:
            conn.close()

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def do_PUT(self):
        self._dispatch("PUT")

    def do_DELETE(self):
        self._dispatch("DELETE")

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()


def main():
    init_db()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Tech Vertex (Python) server running on http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
