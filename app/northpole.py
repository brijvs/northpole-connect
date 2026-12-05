# -*- coding: utf-8 -*-
"""
North Pole Connect -- a Christmas elf dashboard for one household.
Runs entirely on your own machine. Nothing leaves your house.
"""
import hashlib
import os
import re
import secrets
import shutil
import sqlite3
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   send_from_directory, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

import seed

DATA_DIR = os.environ.get("NORTHPOLE_DATA", "/data")
DB_PATH = os.path.join(DATA_DIR, "northpole.db")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
BACKUP_KEEP = 14
TZ = ZoneInfo(os.environ.get("TZ", "Europe/London"))
ALLOWED_IMG = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
HERE = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.config.update(MAX_CONTENT_LENGTH=16 * 1024 * 1024, SESSION_COOKIE_SAMESITE="Lax")


# ==========================================================================
# time
# ==========================================================================
def now():
    return datetime.now(TZ)


def today():
    return now().date()


def xmas_date(d=None):
    """Christmas Day of the season we're currently in."""
    d = d or today()
    return date(d.year if d <= date(d.year, 12, 25) else d.year + 1, 12, 25)


def advent_day(d=None):
    """1..25 during December, else 0."""
    d = d or today()
    return d.day if (d.month == 12 and d.day <= 25) else 0


def sleeps():
    return max((xmas_date() - today()).days, 0)


def daystamp(d, salt):
    return int(hashlib.sha256(f"{d.isoformat()}:{salt}".encode()).hexdigest()[:8], 16)


# ==========================================================================
# database
# ==========================================================================
def connect(timeout=15):
    con = sqlite3.connect(DB_PATH, timeout=timeout)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con


def db():
    if "db" not in g:
        g.db = connect()
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    con = g.pop("db", None)
    if con is not None:
        con.close()


def setting(key, default=None, con=None):
    c = con or db()
    row = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(key, value, con=None):
    c = con or db()
    c.execute("INSERT INTO settings (key,value) VALUES (?,?) "
              "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))
    c.commit()


def init_db():
    for d in (DATA_DIR, UPLOAD_DIR, BACKUP_DIR):
        os.makedirs(d, exist_ok=True)
    con = connect(timeout=30)
    with open(os.path.join(HERE, "schema.sql")) as fh:
        con.executescript(fh.read())
    # Serialise first-run seeding across gunicorn workers.
    con.execute("BEGIN IMMEDIATE")
    if not con.execute("SELECT 1 FROM settings WHERE key='secret_key'").fetchone():
        con.execute("INSERT INTO settings (key,value) VALUES ('secret_key',?)",
                    (secrets.token_urlsafe(48),))
    if not con.execute("SELECT 1 FROM challenges").fetchone():
        con.executemany("INSERT INTO challenges (day,icon,big_text,little_text) VALUES (?,?,?,?)",
                        seed.CHALLENGES)
    if not con.execute("SELECT 1 FROM santa_messages").fetchone():
        con.executemany("INSERT INTO santa_messages (day,subject,body) VALUES (?,?,?)",
                        seed.SANTA_MESSAGES)
    con.commit()
    key = con.execute("SELECT value FROM settings WHERE key='secret_key'").fetchone()["value"]
    con.close()
    return key


app.secret_key = init_db()


def maybe_backup():
    """One SQLite snapshot a day, kept for BACKUP_KEEP days. Cheap to check."""
    stamp = today().isoformat()
    if setting("last_backup") == stamp:
        return
    try:
        dest = os.path.join(BACKUP_DIR, f"northpole-{stamp}.db")
        with connect() as src, sqlite3.connect(dest) as dst:
            src.backup(dst)
        set_setting("last_backup", stamp)
        old = sorted(f for f in os.listdir(BACKUP_DIR) if f.endswith(".db"))
        for f in old[:-BACKUP_KEEP]:
            os.remove(os.path.join(BACKUP_DIR, f))
    except Exception:
        pass


# ==========================================================================
# household: children, elves, and the text placeholders they fill
# ==========================================================================
def children():
    return db().execute("SELECT * FROM children ORDER BY sort, id").fetchall()


def elves():
    return db().execute("SELECT * FROM elves ORDER BY sort, id").fetchall()


def join_names(names):
    names = [n for n in names if n]
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def placeholders():
    kids = children()
    elf = elves()
    kid_names = [c["name"] for c in kids]
    elf_names = [e["name"] for e in elf]
    all_kids = join_names(kid_names) or "the children"
    all_elves = join_names(elf_names) or "the elves"
    bigs = [c["name"] for c in kids if c["mode"] == "big"]
    littles = [c["name"] for c in kids if c["mode"] == "little"]
    elf1 = elf_names[0] if elf_names else all_elves
    return {
        "kids": all_kids,
        "big": bigs[0] if bigs else all_kids,
        "little": littles[0] if littles else all_kids,
        "elves": all_elves,
        "elf1": elf1,
        "elf2": elf_names[1] if len(elf_names) > 1 else elf1,
    }


_PH = re.compile(r"\{(\w+)\}")


def fill(text, ph=None):
    """Substitute {kids}/{big}/{elf1}... Unknown names are left alone."""
    if not text:
        return text
    ph = ph if ph is not None else placeholders()
    return _PH.sub(lambda m: ph.get(m.group(1), m.group(0)), text)


app.jinja_env.filters["fill"] = fill


# ==========================================================================
# domain helpers
# ==========================================================================
def meters(child_id):
    row = db().execute(
        "SELECT nice, listening FROM daily_log WHERE child_id=? AND day<=? AND nice IS NOT NULL "
        "ORDER BY day DESC LIMIT 1", (child_id, today().isoformat())).fetchone()
    if not row:
        return 75, 75
    return row["nice"] if row["nice"] is not None else 75, \
           row["listening"] if row["listening"] is not None else 75


def streak(child_id, field):
    rows = db().execute(f"SELECT day, {field} AS v FROM daily_log WHERE child_id=? AND day<=?",
                        (child_id, today().isoformat())).fetchall()
    vals = {r["day"]: r["v"] for r in rows}
    d = today()
    if d.isoformat() not in vals:
        d -= timedelta(days=1)
    n = 0
    while vals.get(d.isoformat()) == 1:
        n += 1
        d -= timedelta(days=1)
    return n


def today_log(child_id):
    row = db().execute("SELECT * FROM daily_log WHERE child_id=? AND day=?",
                       (child_id, today().isoformat())).fetchone()
    return row or {"bedtime": 0, "shower": 0, "tidy": 0, "helping": 0, "note": None}


def recent_nice(child_id, days=7):
    rows = {r["day"]: r["nice"] for r in db().execute(
        "SELECT day, nice FROM daily_log WHERE child_id=? AND nice IS NOT NULL ORDER BY day",
        (child_id,)).fetchall()}
    start = today() - timedelta(days=days - 1)
    earlier = [v for d, v in rows.items() if d < start.isoformat()]
    val = earlier[-1] if earlier else 75
    out = []
    for i in range(days):
        d = (start + timedelta(days=i)).isoformat()
        if rows.get(d) is not None:
            val = rows[d]
        out.append(val)
    return out


def parcels_for(child_id):
    out = []
    for r in db().execute("SELECT * FROM parcels WHERE child_id=? ORDER BY id", (child_id,)):
        stage = max(0, min(r["stage"], len(seed.STAGES) - 1))
        out.append({"id": r["id"], "codename": r["codename"], "emoji": r["emoji"], "stage": stage,
                    "stage_name": seed.STAGES[stage][0], "stage_icon": seed.STAGES[stage][1],
                    "pct": round((stage + 1) / len(seed.STAGES) * 100),
                    "secret_name": r["secret_name"]})
    return out


def overall_progress():
    rows = db().execute("SELECT stage FROM parcels").fetchall()
    if not rows:
        return 0
    top = len(seed.STAGES) - 1
    return round(sum(min(r["stage"], top) for r in rows) / (len(rows) * top) * 100)


def workshop_status():
    rows = db().execute("SELECT stage FROM parcels").fetchall()
    n = len(rows) or 1
    expected = advent_day() / 24 if advent_day() else 0
    out = []
    for label, need in (("Toy Production", 1), ("Wrapping", 4),
                        ("Quality Check", 3), ("Dispatch Ready", 5)):
        share = sum(1 for r in rows if r["stage"] >= need) / n
        want = max(0.0, expected - (need - 1) * 0.17)
        ok = share >= want - 0.12
        out.append({"label": label, "state": "On Track" if ok else "Elves Working",
                    "ok": ok, "pct": round(share * 100)})
    return out


def santa_feed(limit=8):
    return db().execute(
        "SELECT * FROM santa_messages "
        "WHERE (day IS NOT NULL AND day <= ? AND ? > 0) OR (release_date IS NOT NULL AND release_date <= ?) "
        "ORDER BY COALESCE(release_date, ?||'-12-'||substr('0'||day,-2)) DESC, id DESC LIMIT ?",
        (advent_day(), advent_day(), today().isoformat(), str(today().year), limit)).fetchall()


def letters_for(include_hidden=False):
    rows = db().execute(
        "SELECT l.*, c.name AS child_name, c.emoji AS child_emoji FROM letters l "
        "JOIN children c ON c.id=l.child_id ORDER BY l.id DESC").fetchall()
    nowstamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    out = []
    for r in rows:
        d = dict(r)
        visible = bool(r["reply"]) and (include_hidden or (r["reply_visible_at"] or "") <= nowstamp)
        d["reply_visible"] = visible
        d["reply_pending"] = bool(r["reply"]) and not visible
        out.append(d)
    return out


def elf_day(day=None):
    day = day or today().isoformat()
    row = db().execute("SELECT * FROM elf_log WHERE day=?", (day,)).fetchone()
    spots = db().execute(
        "SELECT e.name, e.emoji, s.spot FROM elf_spots s JOIN elves e ON e.id=s.elf_id "
        "WHERE s.day=? AND s.spot IS NOT NULL AND s.spot<>'' ORDER BY e.sort, e.id", (day,)).fetchall()
    return row, spots


def challenge_today():
    d = advent_day()
    if not d or d > 24:
        return None, set()
    ch = db().execute("SELECT * FROM challenges WHERE day=?", (d,)).fetchone()
    done = {r["child_id"] for r in db().execute(
        "SELECT child_id FROM challenge_done WHERE day=?", (d,))}
    return ch, done


def upcoming_events(limit=6):
    out = []
    for r in db().execute("SELECT * FROM events WHERE on_date>=? ORDER BY on_date LIMIT ?",
                          (today().isoformat(), limit)):
        out.append({"id": r["id"], "title": r["title"], "emoji": r["emoji"],
                    "on_date": r["on_date"], "days": (date.fromisoformat(r["on_date"]) - today()).days})
    return out


def sleigh_state():
    d, x = today(), xmas_date()
    if d == x:
        return "Delivered!", "done"
    if d == x - timedelta(days=1):
        return ("En Route", "flying") if now().hour >= 17 else ("Pre-Flight Checks", "prep")
    return "In the Workshop", "prep"


def weather():
    d = today()
    kinds = [("Snow Showers", "🌨️"), ("Heavy Snow", "❄️"), ("Clear and Freezing", "✨"),
             ("Blizzard", "🌬️"), ("Light Snow", "🌁")]
    k = kinds[daystamp(d, "wx") % len(kinds)]
    return {"temp": -(8 + daystamp(d, "temp") % 18), "label": k[0], "icon": k[1],
            "wind": 5 + daystamp(d, "wind") % 40}


def workforce():
    d = today()
    total = 4700 + daystamp(d, "elves") % 400
    brk = 180 + daystamp(d, "break") % 120
    return {"total": total, "break": brk, "shift": total - brk}


def add_child(con, name, age, mode, emoji=None, accent=None):
    n = con.execute("SELECT COUNT(*) c FROM children").fetchone()["c"]
    cur = con.execute(
        "INSERT INTO children (name, age, mode, emoji, accent, sort) VALUES (?,?,?,?,?,?)",
        (name, age, mode, emoji or seed.CHILD_EMOJI[n % len(seed.CHILD_EMOJI)],
         accent or seed.CHILD_COLOURS[n % len(seed.CHILD_COLOURS)], n))
    cid = cur.lastrowid
    for i, (code, emo, stage) in enumerate(seed.STARTER_PARCELS):
        con.execute("INSERT INTO parcels (child_id, codename, emoji, stage) VALUES (?,?,?,?)",
                    (cid, code.replace("{n}", str(n + 1)), emo, stage))
    return cid


# ==========================================================================
# setup gate, CSRF, context
# ==========================================================================
def is_setup():
    return setting("setup_done") == "1"


@app.before_request
def gate():
    if request.endpoint in ("static", "setup"):
        return None
    if not is_setup():
        return redirect(url_for("setup"))
    maybe_backup()
    if request.method == "POST":
        token = session.get("csrf")
        if not token or request.form.get("csrf") != token:
            abort(400, "Your page was out of date. Go back and try again.")
    return None


@app.context_processor
def inject():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    x = xmas_date()
    xmas_dt = datetime(x.year, x.month, x.day, tzinfo=TZ)
    delta = max(int((xmas_dt - now()).total_seconds()), 0)
    ph = placeholders() if is_setup() else {}
    return {"advent": advent_day(), "sleeps": sleeps(),
            "cd": {"d": delta // 86400, "h": delta % 86400 // 3600,
                   "m": delta % 3600 // 60, "s": delta % 60},
            "xmas_iso": xmas_dt.isoformat(),
            "today_str": today().strftime("%A %-d %B"),
            "today_iso": today().isoformat(),
            "is_admin": session.get("admin", False),
            "csrf_token": session["csrf"],
            "elf_names": ph.get("elves", "the elves"),
            "year": x.year}


def require_admin():
    if not session.get("admin"):
        abort(403)


# ==========================================================================
# first-run setup
# ==========================================================================
@app.route("/setup", methods=["GET", "POST"])
def setup():
    if is_setup():
        return redirect(url_for("dashboard"))
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    if request.method == "POST":
        if request.form.get("csrf") != session.get("csrf"):
            abort(400)
        pw = request.form.get("password") or ""
        if len(pw) < 6:
            flash("Please choose a password of at least 6 characters.", "warn")
            return render_template("setup.html", csrf_token=session["csrf"])
        if pw != request.form.get("password2"):
            flash("The two passwords don't match.", "warn")
            return render_template("setup.html", csrf_token=session["csrf"])

        kids = []
        for i in range(1, 7):
            nm = (request.form.get(f"child_name_{i}") or "").strip()[:40]
            if nm:
                kids.append((nm, request.form.get(f"child_age_{i}", type=int),
                             "little" if request.form.get(f"child_mode_{i}") == "little" else "big"))
        if not kids:
            flash("Add at least one child to get started.", "warn")
            return render_template("setup.html", csrf_token=session["csrf"])

        con = db()
        for nm, age, mode in kids:
            add_child(con, nm, age, mode)
        order = 0
        for i in range(1, 5):
            nm = (request.form.get(f"elf_name_{i}") or "").strip()[:40]
            if nm:
                con.execute("INSERT INTO elves (name, emoji, sort) VALUES (?,?,?)",
                            (nm, "🧝‍♀️" if order == 0 else "🧝", order))
                order += 1
        if order == 0:
            for i, (nm, emo) in enumerate(seed.DEFAULT_ELVES):
                con.execute("INSERT INTO elves (name, emoji, sort) VALUES (?,?,?)", (nm, emo, i))
        x = xmas_date()
        con.execute("INSERT INTO events (title,on_date,emoji) VALUES (?,?,?)",
                    ("Christmas Day", x.isoformat(), "🎄"))
        con.execute("INSERT INTO events (title,on_date,emoji) VALUES (?,?,?)",
                    ("Christmas Eve", (x - timedelta(days=1)).isoformat(), "🌙"))
        con.commit()
        set_setting("admin_password_hash", generate_password_hash(pw), con)
        set_setting("setup_done", "1", con)
        session["admin"] = True
        flash("All set! The elves are now reporting. 🎄", "ok")
        return redirect(url_for("dashboard"))
    return render_template("setup.html", csrf_token=session["csrf"])


# ==========================================================================
# public pages
# ==========================================================================
@app.route("/")
def dashboard():
    elf_list = elves()
    today_spots = {r["elf_id"]: r["spot"] for r in db().execute(
        "SELECT elf_id, spot FROM elf_spots WHERE day=?", (today().isoformat(),))}
    ch, done = challenge_today()
    kids = []
    for i, c in enumerate(children()):
        nice, listening = meters(c["id"])
        log = today_log(c["id"])
        kids.append({"row": c, "nice": nice, "listening": listening,
                     "stars": max(1, round(nice / 20)),
                     "bedtime": log["bedtime"], "shower": log["shower"],
                     "tidy": log["tidy"], "helping": log["helping"],
                     "bedtime_streak": streak(c["id"], "bedtime"),
                     "shower_streak": streak(c["id"], "shower"),
                     "parcels": parcels_for(c["id"]), "spark": recent_nice(c["id"]),
                     "note": log["note"],
                     "elf": elf_list[i % len(elf_list)] if elf_list else None,
                     "elf_spot": (today_spots.get(elf_list[i % len(elf_list)]["id"])
                                  if elf_list else None),
                     "did_challenge": c["id"] in done})
    log, spots = elf_day()
    state, cls = sleigh_state()
    return render_template("dashboard.html", kids=kids, workshop=workshop_status(),
                           progress=overall_progress(), feed=santa_feed(3),
                           elf_log=log, elf_spots=spots, challenge=ch, challenge_done=done,
                           events=upcoming_events(), weather=weather(), workforce=workforce(),
                           sleigh=state, sleigh_cls=cls, elves=elves())


@app.route("/santa")
def santa():
    return render_template("santa.html", kids=children(), letters=letters_for(),
                           picture_notes=seed.PICTURE_NOTES, feed=santa_feed(30))


@app.post("/santa/send")
def santa_send():
    cid = request.form.get("child_id", type=int)
    body = (request.form.get("body") or "").strip()
    if not cid or not body:
        flash("Write something first!", "warn")
        return redirect(url_for("santa"))
    db().execute("INSERT INTO letters (child_id, kind, body) VALUES (?,?,?)",
                 (cid, "picture" if request.form.get("kind") == "picture" else "text", body[:2000]))
    db().commit()
    flash("Your message is on its way to the North Pole! 📮", "ok")
    return redirect(url_for("santa"))


@app.route("/elves")
def elves_page():
    days = [r["day"] for r in db().execute(
        "SELECT day FROM elf_log WHERE day<=? ORDER BY day DESC", (today().isoformat(),))]
    entries = []
    for d in days:
        log, spots = elf_day(d)
        entries.append({"day": d, "log": log, "spots": spots})
    return render_template("elves.html", entries=entries)


@app.post("/challenge/<int:day>/<int:child_id>")
def challenge_tick(day, child_id):
    if day == advent_day():
        db().execute("INSERT OR IGNORE INTO challenge_done (day, child_id) VALUES (?,?)",
                     (day, child_id))
        db().commit()
    return redirect(url_for("dashboard") + "#challenge")


@app.route("/uploads/<path:name>")
def uploads(name):
    return send_from_directory(UPLOAD_DIR, name)


# ==========================================================================
# admin
# ==========================================================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if check_password_hash(setting("admin_password_hash", ""), request.form.get("password", "")):
            session["admin"] = True
            session.permanent = True
            return redirect(url_for("admin"))
        flash("Wrong password.", "warn")
    return render_template("login.html")


@app.get("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("dashboard"))


@app.get("/admin")
def admin():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    kids = []
    for c in children():
        nice, listening = meters(c["id"])
        kids.append({"row": c, "nice": nice, "listening": listening,
                     "log": today_log(c["id"]), "parcels": parcels_for(c["id"])})
    ch, _ = challenge_today()
    log, _ = elf_day()
    spots = {r["elf_id"]: r["spot"] for r in db().execute(
        "SELECT elf_id, spot FROM elf_spots WHERE day=?", (today().isoformat(),))}
    return render_template(
        "admin.html", kids=kids, stages=seed.STAGES, elves=elves(), elf_log=log, elf_spots=spots,
        letters=letters_for(include_hidden=True), events=upcoming_events(30), challenge=ch,
        messages=db().execute("SELECT * FROM santa_messages ORDER BY "
                              "COALESCE(day, 99), release_date, id").fetchall(),
        challenges=db().execute("SELECT * FROM challenges ORDER BY day").fetchall())


@app.post("/admin/child/<int:cid>")
def admin_child(cid):
    require_admin()
    d = today().isoformat()
    con = db()
    con.execute("INSERT OR IGNORE INTO daily_log (child_id, day) VALUES (?,?)", (cid, d))
    con.execute("UPDATE daily_log SET nice=?, listening=?, bedtime=?, shower=?, tidy=?, "
                "helping=?, note=? WHERE child_id=? AND day=?",
                (request.form.get("nice", type=int), request.form.get("listening", type=int),
                 1 if request.form.get("bedtime") else 0, 1 if request.form.get("shower") else 0,
                 1 if request.form.get("tidy") else 0, 1 if request.form.get("helping") else 0,
                 (request.form.get("note") or "").strip()[:500] or None, cid, d))
    con.commit()
    flash("Saved.", "ok")
    return redirect(url_for("admin"))


@app.post("/admin/children/add")
def admin_child_add():
    require_admin()
    name = (request.form.get("name") or "").strip()[:40]
    if not name:
        flash("Give them a name.", "warn")
        return redirect(url_for("admin") + "#family")
    con = db()
    add_child(con, name, request.form.get("age", type=int),
              "little" if request.form.get("mode") == "little" else "big",
              (request.form.get("emoji") or "").strip()[:8] or None)
    con.commit()
    flash(f"{name} added, with three parcels in the workshop.", "ok")
    return redirect(url_for("admin") + "#family")


@app.post("/admin/children/<int:cid>/edit")
def admin_child_edit(cid):
    require_admin()
    name = (request.form.get("name") or "").strip()[:40]
    if name:
        db().execute("UPDATE children SET name=?, age=?, mode=?, emoji=?, sort=? WHERE id=?",
                     (name, request.form.get("age", type=int),
                      "little" if request.form.get("mode") == "little" else "big",
                      (request.form.get("emoji") or "⭐").strip()[:8],
                      request.form.get("sort", type=int) or 0, cid))
        db().commit()
        flash("Updated.", "ok")
    return redirect(url_for("admin") + "#family")


@app.post("/admin/children/<int:cid>/delete")
def admin_child_delete(cid):
    require_admin()
    row = db().execute("SELECT name FROM children WHERE id=?", (cid,)).fetchone()
    db().execute("DELETE FROM children WHERE id=?", (cid,))
    db().commit()
    flash(f"Removed {row['name'] if row else 'that child'} and everything recorded for them.", "ok")
    return redirect(url_for("admin") + "#family")


@app.post("/admin/elves/add")
def admin_elf_add():
    require_admin()
    name = (request.form.get("name") or "").strip()[:40]
    if name:
        n = db().execute("SELECT COUNT(*) c FROM elves").fetchone()["c"]
        db().execute("INSERT INTO elves (name, emoji, sort) VALUES (?,?,?)",
                     (name, (request.form.get("emoji") or "🧝").strip()[:8], n))
        db().commit()
        flash(f"{name} has joined the household.", "ok")
    return redirect(url_for("admin") + "#family")


@app.post("/admin/elves/<int:eid>/edit")
def admin_elf_edit(eid):
    require_admin()
    name = (request.form.get("name") or "").strip()[:40]
    if name:
        db().execute("UPDATE elves SET name=?, emoji=? WHERE id=?",
                     (name, (request.form.get("emoji") or "🧝").strip()[:8], eid))
        db().commit()
        flash("Elf updated.", "ok")
    return redirect(url_for("admin") + "#family")


@app.post("/admin/elves/<int:eid>/delete")
def admin_elf_delete(eid):
    require_admin()
    db().execute("DELETE FROM elves WHERE id=?", (eid,))
    db().commit()
    return redirect(url_for("admin") + "#family")


@app.post("/admin/parcel/<int:pid>")
def admin_parcel(pid):
    require_admin()
    db().execute("UPDATE parcels SET stage=?, codename=?, secret_name=? WHERE id=?",
                 (request.form.get("stage", type=int) or 0,
                  (request.form.get("codename") or "Parcel").strip()[:60],
                  (request.form.get("secret_name") or "").strip()[:120] or None, pid))
    db().commit()
    flash("Parcel updated.", "ok")
    return redirect(url_for("admin"))


@app.post("/admin/santa")
def admin_santa():
    require_admin()
    subject = (request.form.get("subject") or "").strip()[:120]
    body = (request.form.get("body") or "").strip()[:4000]
    when = (request.form.get("release_date") or "").strip()[:10]
    if subject and body:
        db().execute("INSERT INTO santa_messages (release_date, subject, body, custom) VALUES (?,?,?,1)",
                     (when if re.fullmatch(r"\d{4}-\d{2}-\d{2}", when) else today().isoformat(),
                      subject, body))
        db().commit()
        flash("Message from Santa queued.", "ok")
    return redirect(url_for("admin"))


@app.post("/admin/santa/<int:mid>/edit")
def admin_santa_edit(mid):
    require_admin()
    subject = (request.form.get("subject") or "").strip()[:120]
    body = (request.form.get("body") or "").strip()[:4000]
    if subject and body:
        db().execute("UPDATE santa_messages SET subject=?, body=? WHERE id=?", (subject, body, mid))
        db().commit()
        flash("Letter updated.", "ok")
    return redirect(url_for("admin") + "#letters")


@app.post("/admin/santa/<int:mid>/delete")
def admin_santa_delete(mid):
    require_admin()
    db().execute("DELETE FROM santa_messages WHERE id=?", (mid,))
    db().commit()
    return redirect(url_for("admin") + "#letters")


@app.post("/admin/letter/<int:lid>/reply")
def admin_letter_reply(lid):
    require_admin()
    reply = (request.form.get("reply") or "").strip()[:2000]
    delay = request.form.get("delay", type=int) or 0
    if reply:
        visible = (datetime.now(timezone.utc) + timedelta(minutes=delay)).strftime("%Y-%m-%d %H:%M:%S")
        db().execute("UPDATE letters SET reply=?, reply_visible_at=? WHERE id=?",
                     (reply, visible, lid))
        db().commit()
        flash(f"Santa will reply in {delay} minutes." if delay else "Santa has replied.", "ok")
    return redirect(url_for("admin"))


@app.post("/admin/elf-report")
def admin_elf_report():
    require_admin()
    d = (request.form.get("day") or today().isoformat())[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
        d = today().isoformat()
    con = db()
    con.execute("INSERT OR IGNORE INTO elf_log (day) VALUES (?)", (d,))
    con.execute("UPDATE elf_log SET note=? WHERE day=?",
                ((request.form.get("note") or "").strip()[:500] or None, d))
    for e in elves():
        spot = (request.form.get(f"spot_{e['id']}") or "").strip()[:200] or None
        con.execute("INSERT INTO elf_spots (day, elf_id, spot) VALUES (?,?,?) "
                    "ON CONFLICT(day, elf_id) DO UPDATE SET spot=excluded.spot", (d, e["id"], spot))
    f = request.files.get("photo")
    if f and f.filename:
        ext = os.path.splitext(f.filename)[1].lower()
        if ext not in ALLOWED_IMG:
            flash("Photos must be jpg, png, webp or gif.", "warn")
            con.commit()
            return redirect(url_for("admin"))
        name = secure_filename(f"elf-{d}-{secrets.token_hex(4)}{ext}")
        path = os.path.join(UPLOAD_DIR, name)
        f.save(path)
        try:
            from PIL import Image
            im = Image.open(path)
            im.thumbnail((1600, 1600))
            if im.mode not in ("RGB", "L", "RGBA"):
                im = im.convert("RGBA" if ext == ".png" else "RGB")
            # Pillow only writes EXIF back if handed it explicitly, so this
            # re-save strips the GPS tags off a phone photo.
            im.save(path)
        except Exception:
            pass
        con.execute("UPDATE elf_log SET photo=? WHERE day=?", (name, d))
    con.commit()
    flash("Elf report filed.", "ok")
    return redirect(url_for("admin"))


@app.post("/admin/event")
def admin_event():
    require_admin()
    title = (request.form.get("title") or "").strip()[:80]
    on_date = (request.form.get("on_date") or "").strip()[:10]
    if title and re.fullmatch(r"\d{4}-\d{2}-\d{2}", on_date):
        db().execute("INSERT INTO events (title,on_date,emoji) VALUES (?,?,?)",
                     (title, on_date, (request.form.get("emoji") or "⭐").strip()[:8]))
        db().commit()
        flash("Countdown added.", "ok")
    else:
        flash("Need a title and a date.", "warn")
    return redirect(url_for("admin"))


@app.post("/admin/event/<int:eid>/delete")
def admin_event_delete(eid):
    require_admin()
    db().execute("DELETE FROM events WHERE id=?", (eid,))
    db().commit()
    return redirect(url_for("admin"))


@app.post("/admin/challenge/<int:day>")
def admin_challenge(day):
    require_admin()
    db().execute("UPDATE challenges SET icon=?, big_text=?, little_text=? WHERE day=?",
                 ((request.form.get("icon") or "🌟").strip()[:8],
                  (request.form.get("big_text") or "").strip()[:300],
                  (request.form.get("little_text") or "").strip()[:60], day))
    db().commit()
    flash("Challenge updated.", "ok")
    return redirect(url_for("admin") + "#challenges")


@app.post("/admin/password")
def admin_password():
    require_admin()
    pw = request.form.get("password") or ""
    if len(pw) < 6:
        flash("Password needs at least 6 characters.", "warn")
    elif pw != request.form.get("password2"):
        flash("The two passwords don't match.", "warn")
    else:
        set_setting("admin_password_hash", generate_password_hash(pw))
        flash("Password changed.", "ok")
    return redirect(url_for("admin"))


@app.errorhandler(403)
def forbidden(_e):
    return render_template("login.html", denied=True), 403


@app.errorhandler(400)
def badreq(e):
    return render_template("login.html", denied=False,
                           message=getattr(e, "description", "Something went wrong.")), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
