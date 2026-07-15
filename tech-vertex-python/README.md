# Tech Vertex — Python Backend Version

Backend ab pure Python standard library mein hai (`http.server` + `sqlite3`).
Koi `pip install` nahi karna — sirf Python 3 chahiye (3.9+).

## Chalane ka tareeqa
```
cd backend
python3 server.py
```
Browser mein kholo: http://localhost:4000

## Admin dashboard
http://localhost:4000/admin/login.html
Username: `admin`
Password: `techvertex2026`

## Structure
- `backend/db.py` — SQLite schema + seed data
- `backend/server.py` — REST API + static file server (frontend bhi isi se serve hota hai)
- `frontend/` — same HTML/CSS/JS jo pehle tha (koi change nahi, kyunki API same hai)

Note: `techvertex.db` pehli baar chalane par khud ban jayega.
