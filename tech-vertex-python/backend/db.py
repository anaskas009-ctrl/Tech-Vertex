# db.py — SQLite database layer (Python standard library only, no pip installs needed)
import sqlite3
import json
import os
import hashlib
import secrets

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "techvertex.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS services (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  summary TEXT NOT NULL,
  icon TEXT NOT NULL,
  items TEXT NOT NULL,
  sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS portfolio (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  client TEXT NOT NULL,
  category TEXT NOT NULL,
  summary TEXT NOT NULL,
  tech TEXT NOT NULL,
  result_metric TEXT,
  result_label TEXT,
  image_gradient TEXT,
  live_url TEXT,
  sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS testimonials (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  author TEXT NOT NULL,
  role TEXT NOT NULL,
  company TEXT NOT NULL,
  quote TEXT NOT NULL,
  rating INTEGER DEFAULT 5,
  sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS pricing_plans (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  price_monthly INTEGER NOT NULL,
  tagline TEXT,
  features TEXT NOT NULL,
  is_featured INTEGER DEFAULT 0,
  sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS blog_posts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  category TEXT NOT NULL,
  excerpt TEXT NOT NULL,
  body TEXT NOT NULL,
  author TEXT NOT NULL,
  read_minutes INTEGER DEFAULT 5,
  published_at TEXT NOT NULL,
  tags TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS team_members (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  role TEXT NOT NULL,
  bio TEXT NOT NULL,
  initials TEXT NOT NULL,
  sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS careers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  department TEXT NOT NULL,
  location TEXT NOT NULL,
  employment_type TEXT NOT NULL,
  description TEXT NOT NULL,
  is_open INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  phone TEXT,
  subject TEXT,
  message TEXT NOT NULL,
  status TEXT DEFAULT 'new',
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS newsletter_subscribers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT UNIQUE NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS job_applications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  career_id INTEGER,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  cover_note TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS admin_users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  salt TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  username TEXT NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS site_stats (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  label TEXT NOT NULL,
  value INTEGER NOT NULL,
  suffix TEXT DEFAULT ''
);
"""


def hash_password(password: str, salt: str) -> str:
    return hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()


def seed_if_empty(conn):
    count = conn.execute("SELECT COUNT(*) c FROM services").fetchone()["c"]
    if count > 0:
        return

    services = [
        ("Marketing", "digital-marketing", "Digital Marketing", "Full-funnel paid and organic campaigns across every major platform.", "megaphone",
         json.dumps(["Facebook Ads", "Instagram Ads", "Google Ads", "TikTok Ads", "LinkedIn Ads", "YouTube Ads", "Email Marketing", "SMS Marketing", "Influencer Marketing"]), 1),
        ("Marketing", "seo", "SEO", "Technical, on-page and off-page SEO built for durable rankings.", "search",
         json.dumps(["On-Page SEO", "Off-Page SEO", "Technical SEO", "Local SEO", "Ecommerce SEO", "Keyword Research", "Competitor Analysis", "SEO Audit", "Link Building", "Monthly SEO Reports"]), 2),
        ("Design", "graphic-design", "Graphic Designing", "Visual identity systems and marketing collateral that hold up at any size.", "palette",
         json.dumps(["Logo Design", "Brand Identity", "Social Media Posts", "Banner Design", "Flyer Design", "Brochure Design", "Packaging Design", "Business Cards", "Infographics", "UI Design", "UX Design"]), 3),
        ("Development", "web-development", "Website Development", "Fast, accessible, conversion-ready websites on modern stacks.", "code",
         json.dumps(["Business Websites", "Ecommerce Stores", "Landing Pages", "Portfolio Websites", "CMS Websites", "WordPress", "React", "Next.js", "Laravel", "Django"]), 4),
        ("Development", "software-development", "Software Development", "Custom systems that model how your business actually runs.", "terminal",
         json.dumps(["CRM Systems", "ERP Systems", "POS Systems", "HR Management", "Inventory Management", "Custom Software", "SaaS Applications"]), 5),
        ("Development", "mobile-apps", "Mobile App Development", "Native-feel apps for iOS and Android from one codebase or two.", "smartphone",
         json.dumps(["Android Apps", "iOS Apps", "Flutter", "React Native"]), 6),
        ("Development", "database-services", "Database Services", "Schema design, optimization and migration for data you can trust.", "database",
         json.dumps(["MySQL", "PostgreSQL", "SQL Server", "MongoDB", "Firebase", "Database Design", "Database Optimization", "Backup Solutions", "Data Migration", "Cloud Databases"]), 7),
        ("Branding", "branding", "Branding", "Strategy and identity work that gives a company a point of view.", "sparkles",
         json.dumps(["Brand Strategy", "Brand Identity", "Corporate Identity", "Marketing Materials"]), 8),
        ("Media", "video-production", "Video Production", "Motion and edit work built for retention, not just polish.", "film",
         json.dumps(["Motion Graphics", "Video Editing", "Promotional Videos", "Reels", "Animation", "YouTube Editing"]), 9),
        ("AI & Automation", "ai-services", "AI Services", "Applied AI that removes repetitive work from the business.", "brain",
         json.dumps(["AI Chatbots", "Automation", "Workflow Automation", "AI Content Generation", "AI Customer Support"]), 10),
        ("Infrastructure", "cloud-services", "Cloud Services", "Infrastructure that scales with traffic instead of against it.", "cloud",
         json.dumps(["AWS", "Azure", "Google Cloud", "Hosting", "VPS", "Domain Management"]), 11),
        ("Infrastructure", "cyber-security", "Cyber Security", "Audits and hardening so growth never outpaces protection.", "shield",
         json.dumps(["Security Audits", "Penetration Testing", "SSL", "Website Security", "Data Protection"]), 12),
    ]
    conn.executemany(
        "INSERT INTO services (category, slug, title, summary, icon, items, sort_order) VALUES (?,?,?,?,?,?,?)",
        services,
    )

    portfolio = [
        ("Northbound Retail Relaunch", "Northbound Goods", "Ecommerce", "Rebuilt a legacy storefront into a headless Next.js experience with a new checkout flow.", "Next.js, Stripe, PostgreSQL", "+142%", "conversion rate", "g1", "#", 1),
        ("Ledger CRM Platform", "Finlogic", "Software", "Custom CRM replacing three disconnected spreadsheet tools with one pipeline view.", "React, Node.js, PostgreSQL", "11 hrs/wk", "saved per rep", "g2", "#", 2),
        ("Solace Wellness App", "Solace Health", "Mobile", "Cross-platform booking and telehealth app for a 40-clinic network.", "React Native, Firebase", "4.8★", "app store rating", "g3", "#", 3),
        ("Aurora SEO Turnaround", "Aurora Interiors", "SEO", "Technical SEO overhaul and content system for a national furniture brand.", "Technical SEO, Content", "+318%", "organic traffic", "g4", "#", 4),
        ("Vantage Brand System", "Vantage Capital", "Branding", "Full identity system for a fintech spin-out, from wordmark to pitch deck.", "Brand Strategy, Identity", "3 wks", "to full rebrand", "g5", "#", 5),
        ("Marrow ERP Rollout", "Marrow Foods", "Software", "Inventory and supply-chain ERP replacing manual stock tracking across 6 warehouses.", "Laravel, MySQL, AWS", "99.2%", "stock accuracy", "g6", "#", 6),
    ]
    conn.executemany(
        "INSERT INTO portfolio (title, client, category, summary, tech, result_metric, result_label, image_gradient, live_url, sort_order) VALUES (?,?,?,?,?,?,?,?,?,?)",
        portfolio,
    )

    testimonials = [
        ("Priya Nathan", "VP Marketing", "Northbound Goods", "They rebuilt our entire funnel and were honest the whole way through about what would and would not move the needle.", 5, 1),
        ("Marcus Webb", "Founder", "Finlogic", "The CRM they built fit how our team already worked instead of forcing us to change. Adoption was instant.", 5, 2),
        ("Elena Sato", "COO", "Solace Health", "Deadlines were real deadlines. Every milestone in the plan actually shipped on the date it said it would.", 5, 3),
        ("Devon Cole", "CMO", "Aurora Interiors", "Our organic traffic more than tripled in five months without a single black-hat shortcut.", 5, 4),
    ]
    conn.executemany(
        "INSERT INTO testimonials (author, role, company, quote, rating, sort_order) VALUES (?,?,?,?,?,?)",
        testimonials,
    )

    pricing = [
        ("Starter", 1200, "For teams validating a new channel",
         json.dumps(["1 core service line", "Monthly strategy call", "Standard reporting dashboard", "Email support", "30-day rolling contract"]), 0, 1),
        ("Professional", 3200, "For teams ready to scale a working channel",
         json.dumps(["Up to 3 service lines", "Bi-weekly strategy calls", "Custom reporting dashboard", "Priority support", "Dedicated account lead"]), 1, 2),
        ("Business", 6500, "For teams running multi-channel growth",
         json.dumps(["Up to 6 service lines", "Weekly strategy calls", "Real-time analytics suite", "24/5 priority support", "Dedicated pod (strategist + specialists)"]), 0, 3),
        ("Enterprise", 0, "For organizations with custom scope",
         json.dumps(["Unlimited service lines", "Custom SLAs & reporting", "Dedicated engineering pod", "White-glove onboarding", "Quarterly business reviews"]), 0, 4),
    ]
    conn.executemany(
        "INSERT INTO pricing_plans (name, price_monthly, tagline, features, is_featured, sort_order) VALUES (?,?,?,?,?,?)",
        pricing,
    )

    blog = [
        ("What Actually Moves Core Web Vitals in 2026", "core-web-vitals-2026", "Development", "Most Core Web Vitals advice is two years stale. Here is what still matters.", "Long-form article body would go here in a full build...", "Amara Osei", 7, "2026-06-02", json.dumps(["SEO", "Performance", "Web Development"])),
        ("A Practical Framework for Choosing Ad Platforms", "choosing-ad-platforms", "Marketing", "Not every brand belongs on every platform. Here is how we decide budget allocation.", "Long-form article body would go here in a full build...", "Jordan Vance", 6, "2026-05-18", json.dumps(["Advertising", "Strategy"])),
        ("Why Most Rebrands Fail in the First 90 Days", "rebrands-first-90-days", "Branding", "A rebrand is not a launch, it is an operating change. Most teams treat it like the former.", "Long-form article body would go here in a full build...", "Priya Chandran", 5, "2026-04-30", json.dumps(["Branding", "Strategy"])),
    ]
    conn.executemany(
        "INSERT INTO blog_posts (title, slug, category, excerpt, body, author, read_minutes, published_at, tags) VALUES (?,?,?,?,?,?,?,?,?)",
        blog,
    )

    team = [
        ("Sana Iqbal", "Founder & CEO", "Started Tech Vertex after ten years leading growth at two Y Combinator companies.", "SI", 1),
        ("Marcus Webb", "Head of Engineering", "Leads the software and platform team across web, mobile and infrastructure.", "MW", 2),
        ("Amara Osei", "Head of SEO & Content", "Ten years in technical SEO across ecommerce and B2B SaaS.", "AO", 3),
        ("Jordan Vance", "Head of Paid Media", "Manages eight-figure annual ad spend across performance channels.", "JV", 4),
    ]
    conn.executemany(
        "INSERT INTO team_members (name, role, bio, initials, sort_order) VALUES (?,?,?,?,?)",
        team,
    )

    careers = [
        ("Senior Full-Stack Engineer", "Engineering", "Remote", "Full-time", "Own features end to end across our Next.js and Node.js stack.", 1),
        ("Paid Media Strategist", "Marketing", "Remote", "Full-time", "Plan and run paid campaigns across Meta, Google and TikTok for a portfolio of clients.", 1),
        ("Product Designer", "Design", "Hybrid", "Full-time", "Design across web, mobile and brand identity work for a range of client verticals.", 1),
    ]
    conn.executemany(
        "INSERT INTO careers (title, department, location, employment_type, description, is_open) VALUES (?,?,?,?,?,?)",
        careers,
    )

    stats = [
        ("Projects delivered", 240, "+"),
        ("Client retention", 94, "%"),
        ("Team members", 38, ""),
        ("Years operating", 9, ""),
    ]
    conn.executemany("INSERT INTO site_stats (label, value, suffix) VALUES (?,?,?)", stats)

    # default admin user: admin / techvertex2026 (change after first login)
    salt = secrets.token_hex(16)
    pw_hash = hash_password("techvertex2026", salt)
    conn.execute(
        "INSERT OR IGNORE INTO admin_users (username, password_hash, salt) VALUES (?,?,?)",
        ("admin", pw_hash, salt),
    )

    conn.commit()
    print("Database seeded.")


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA)
    seed_if_empty(conn)
    conn.close()
