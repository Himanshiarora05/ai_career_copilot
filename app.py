import os
import secrets
import hashlib
import re
from sqlalchemy import func
from werkzeug.middleware.proxy_fix import ProxyFix
from datetime import datetime, timedelta
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask import Flask, render_template, request, redirect, session
from db import engine, Base, SessionLocal
from ai import analyze_resume ,analyze_resume_range, improve_resume , write_cover_letter, find_best_roles
import models
import PyPDF2
import docx
import json
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from io import BytesIO
from xml.sax.saxutils import escape
from flask import send_file
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from privacy import redact_text
load_dotenv()
app = Flask(__name__)
# Load environment variables; fails loudly if missing

# On a host behind a proxy (Render, Railway...), set TRUST_PROXY=1 so the limiter sees real IPs
if os.getenv("TRUST_PROXY") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

EMAIL_OK = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app.secret_key = os.environ["SECRET_KEY"]  # Required secret
# Cookie safety
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,       # JavaScript cannot read the session cookie
    SESSION_COOKIE_SAMESITE="Lax",      # not sent on cross-site POSTs
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE") == "1",   # set COOKIE_SECURE=1 once hosted on https
    PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
    MAX_CONTENT_LENGTH=5 * 1024 * 1024,  # reject uploads larger than 5 MB
)

csrf = CSRFProtect(app)
# Rate limiting (in-memory storage: fine for development)
def user_or_ip():
    return session.get("user") or get_remote_address()

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=[],
    storage_uri=os.getenv("RATELIMIT_STORAGE_URI","memory://"),
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Home
@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return redirect("/login")

@app.route("/signup", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def signup():
    db = SessionLocal()
    try:
        if request.method == "POST":
            email = (request.form.get("email") or "").strip().lower()
            password = request.form.get("password") or ""
            if not EMAIL_OK.match(email) or len(email) > 254:
                return render_template("signup.html", error="Enter a valid email address.")
            if len(password) < 8:
                return render_template("signup.html", error="Use at least 8 characters for the password.")
            if db.query(models.User).filter(func.lower(models.User.email) == email).first():
                return render_template("signup.html", error="An account with this email already exists")
            user = models.User(email=email, password=generate_password_hash(password))
            db.add(user)
            db.commit()
            return redirect("/login")
        return render_template("signup.html")
    finally:
        db.close()


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute", methods=["POST"])
def login():
    db = SessionLocal()
    try:
        if request.method == "POST":
            email = (request.form.get("email") or "").strip().lower()
            password = request.form.get("password") or ""
            user = db.query(models.User).filter(func.lower(models.User.email) == email).first()
            if user and check_password_hash(user.password, password):
                session.clear()                 # drop any old session data
                session["user"] = user.email
                session.permanent = True        # applies the 12-hour lifetime
                return redirect("/dashboard")
            return render_template("login.html", error="Invalid email or password")
        return render_template("login.html")
    finally:
        db.close()


def _hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


@app.route("/forgot", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def forgot():
    message = None
    if request.method == "POST":
        email = (request.form.get("email") or "").strip()
        db = SessionLocal()
        try:
            user = db.query(models.User).filter_by(email=email).first()
            if user:
                token = secrets.token_urlsafe(32)
                user.reset_token_hash = _hash_token(token)
                user.reset_expires = datetime.utcnow() + timedelta(minutes=30)
                db.commit()
                # DEVELOPMENT ONLY: replace this print with sending an email
                if os.getenv("FLASK_DEBUG") == "1":
                    print(f"\nPASSWORD RESET LINK for {email}:\nhttp://127.0.0.1:5000/reset/{token}\n")
        finally:
            db.close()
        # same message whether or not the account exists
        message = ("If that email has an account, a reset link has been created."
                   if os.getenv("FLASK_DEBUG") == "1"
                   else "Password reset by email is not available yet. Please contact the site owner.")
    return render_template("forgot.html", message=message)


@app.route("/reset/<token>", methods=["GET", "POST"])
@limiter.limit("10 per hour", methods=["POST"])
def reset_password(token):
    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(reset_token_hash=_hash_token(token)).first()
        if not user or not user.reset_expires or user.reset_expires < datetime.utcnow():
            return render_template("reset.html", invalid=True, error=None)

        if request.method == "POST":
            password = request.form.get("password") or ""
            confirm = request.form.get("confirm") or ""
            if len(password) < 6:
                return render_template("reset.html", invalid=False,
                                       error="Use at least 6 characters.")
            if password != confirm:
                return render_template("reset.html", invalid=False,
                                       error="The two passwords do not match.")
            user.password = generate_password_hash(password)
            user.reset_token_hash = None      # token works only once
            user.reset_expires = None
            db.commit()
            return redirect("/login")

        return render_template("reset.html", invalid=False, error=None)
    finally:
        db.close()

@app.route("/privacy")
def privacy():
    if "user" not in session:
        return redirect("/login")
    return render_template("privacy.html", error=None)


@app.route("/privacy/delete-reports", methods=["POST"])
@limiter.limit("5 per hour", key_func=user_or_ip)
def delete_all_reports():
    if "user" not in session:
        return redirect("/login")
    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        db.query(models.Reports).filter_by(user_id=user.id).delete()
        # if a RoadmapItem table exists later, delete the user's rows here too
        db.commit()
    finally:
        db.close()
    return redirect("/history")


@app.route("/privacy/delete-account", methods=["POST"])
@limiter.limit("5 per hour", key_func=user_or_ip)
def delete_account():
    if "user" not in session:
        return redirect("/login")
    password = request.form.get("password") or ""
    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        if not check_password_hash(user.password, password):
            return render_template("privacy.html", error="Wrong password. Your account was not deleted.")
        db.query(models.Reports).filter_by(user_id=user.id).delete()
        db.delete(user)
        db.commit()
    finally:
        db.close()
    session.clear()
    return redirect("/signup")

# Dashboard
@app.route("/dashboard", methods=["GET", "POST"])
@limiter.limit("12 per hour", key_func=user_or_ip, methods=["POST"] , cost=lambda: 3 if request.form.get("range") else 1)
def dashboard():
    if "user" not in session:
        return redirect("/login")

    result = None
    if request.method == "POST":
        user_goal = request.form.get("role")
        resume_text = request.form.get("resume")
        file = request.files.get("file")

        if file and file.filename != "":
            if file.filename.lower().endswith(".pdf"):
                try:
                    pdf_reader = PyPDF2.PdfReader(file)
                    if len(pdf_reader.pages) > 10:
                        raise ValueError("PDF has more than 10 pages")
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() or ""
                    resume_text = text
                except Exception as e:
                    result = {"error": f"PDF error: {e}"}
            elif file.filename.lower().endswith(".docx"):
                try:
                    d = docx.Document(file)
                    resume_text = "\n".join(p.text for p in d.paragraphs)
                except Exception as e:
                    result = {"error": f"Docx error: {e}"}

        if resume_text and user_goal and not result:
            try:
                # Truncate resume text to 8000 characters before sending to the AI
                resume_text = redact_text(resume_text)
                if len(resume_text) > 8000:
                    resume_text = resume_text[:8000]

                if request.form.get("range"):
                    result = analyze_resume_range(resume_text, user_goal)
                else:
                    result = analyze_resume(resume_text, user_goal)

                # only save successful analyses
                if not result.get("error"):
                    db = SessionLocal()
                    try:
                        user = db.query(models.User).filter_by(email=session["user"]).first()
                        report = models.Reports(
                            user_id=user.id,
                            goal = user_goal[:200],
                            score= result.get("score"),
                            resume_text=resume_text,
                            result=json.dumps(result),
                        )
                        db.add(report)
                        db.commit()
                    finally:
                        db.close()
            except Exception as e:
                import traceback
                traceback.print_exc()
                result = {"error": f"AI error: {e}"}

    return render_template("dashboard.html", user=session["user"], result=result)

# History
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        reports = (
            db.query(models.Reports)
            .filter_by(user_id=user.id)
            .order_by(models.Reports.id.desc())     # newest first
            .all()
        )

        parsed_reports = []
        for r in reports:
            try:
                parsed_result = json.loads(r.result)
            except Exception:
                parsed_result = {}
            parsed_reports.append({
                "id": r.id,
                "goal": r.goal or "Not recorded",
                "score": r.score,
                "resume": r.resume_text or "",
                "result": parsed_result,
            })
    finally:
        db.close()

    # oldest first, so the chart reads left to right in time order
    chart_data = [
        {"id": p["id"], "goal": p["goal"], "score": p["score"]}
        for p in reversed(parsed_reports)
        if p["score"] is not None
    ]

    return render_template("history.html", reports=parsed_reports, chart_data=chart_data)
# Delete a report
@app.route("/delete/<int:report_id>", methods=["POST"])
def delete_report(report_id):
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        # only delete if the report belongs to the logged-in user
        report = db.query(models.Reports).filter_by(id=report_id, user_id=user.id).first()
        if report:
            db.delete(report)
            db.commit()
    finally:
        db.close()

    return redirect("/history")

def _clean(text):
    """Make text safe for reportlab's built-in fonts (Latin-1 only) and XML."""
    text = str(text).encode("latin-1", "replace").decode("latin-1")
    return escape(text)


# Download a report as PDF
@app.route("/report/<int:report_id>/pdf")
def download_report(report_id):
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        # only allow downloading your own reports
        r = db.query(models.Reports).filter_by(id=report_id, user_id=user.id).first()
        if not r:
            return redirect("/history")
        goal = r.goal or "Not recorded"
        score = r.score
        try:
            data = json.loads(r.result)
        except Exception:
            data = {}
    finally:
        db.close()

    styles = getSampleStyleSheet()
    story = [
        Paragraph("AI Career Copilot - Resume Analysis", styles["Title"]),
        Paragraph(f"Target role: {_clean(goal)}", styles["Heading3"]),
    ]
    if score is not None:
        story.append(Paragraph(f"Match score: {score}/100", styles["Heading3"]))
    if data.get("score_reason"):
        story.append(Paragraph(_clean(data["score_reason"]), styles["Italic"]))
    story.append(Spacer(1, 12))

    sections = [
        ("Skills", "skills"),
        ("Missing Skills", "missing_skills"),
        ("Roadmap", "roadmap"),
        ("Interview Questions", "interview_questions"),
    ]
    for title, key in sections:
        items = data.get(key, [])
        if not items:
            continue
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(ListFlowable(
            [ListItem(Paragraph(_clean(i), styles["BodyText"])) for i in items],
            bulletType="bullet",
        ))
        story.append(Spacer(1, 10))

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title=f"Report {report_id}",
                            leftMargin=50, rightMargin=50, topMargin=50, bottomMargin=50)
    doc.build(story)
    buf.seek(0)

    return send_file(buf, mimetype="application/pdf", as_attachment=True,
                     download_name=f"career-report-{report_id}.pdf")


def _only_in_first(first, second):
    """Items in `first` that are not in `second` (case-insensitive)."""
    second_set = {str(s).lower() for s in second}
    return [s for s in first if str(s).lower() not in second_set]

@app.route("/report/<int:report_id>/improve", methods=["POST"])
@limiter.limit("5 per hour", key_func=user_or_ip)
def improve_report(report_id):
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        r = db.query(models.Reports).filter_by(id=report_id, user_id=user.id).first()
        if not r:
            return redirect("/history")
        resume_text = r.resume_text or ""
        goal = r.goal or "the target role"
    finally:
        db.close()

    tips = improve_resume(resume_text, goal)
    return render_template("improve.html", tips=tips, goal=goal, report_id=report_id)

@app.route("/report/<int:report_id>/cover", methods=["GET", "POST"])
@limiter.limit("5 per hour", key_func=user_or_ip, methods=["POST"])
def cover_letter(report_id):
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        r = db.query(models.Reports).filter_by(id=report_id, user_id=user.id).first()
        if not r:
            return redirect("/history")
        resume_text = r.resume_text or ""
        goal = r.goal or "the target role"
    finally:
        db.close()

    letter = None
    company = ""
    if request.method == "POST":
        company = (request.form.get("company") or "").strip()[:100]
        jd = (request.form.get("jd") or "").strip()
        letter = write_cover_letter(resume_text, goal, company, jd)

    return render_template("cover.html", report_id=report_id, goal=goal,
                           company=company, letter=letter)

@app.route("/report/<int:report_id>/roles", methods=["POST"])
@limiter.limit("5 per hour", key_func=user_or_ip)
def best_roles(report_id):
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        r = db.query(models.Reports).filter_by(id=report_id, user_id=user.id).first()
        if not r:
            return redirect("/history")
        resume_text = r.resume_text or ""
        goal = r.goal or ""
    finally:
        db.close()

    data = find_best_roles(resume_text, goal)
    return render_template("roles.html", data=data, goal=goal, report_id=report_id)

@app.route("/compare")
def compare():
    if "user" not in session:
        return redirect("/login")

    a_id = request.args.get("a", type=int)
    b_id = request.args.get("b", type=int)
    if not a_id or not b_id or a_id == b_id:
        return redirect("/history")

    db = SessionLocal()
    try:
        user = db.query(models.User).filter_by(email=session["user"]).first()
        rows = (
            db.query(models.Reports)
            .filter(models.Reports.user_id == user.id,
                    models.Reports.id.in_([a_id, b_id]))
            .all()
        )
        by_id = {r.id: r for r in rows}
        if a_id not in by_id or b_id not in by_id:
            return redirect("/history")

        def pack(r):
            try:
                data = json.loads(r.result)
            except Exception:
                data = {}
            return {"id": r.id, "goal": r.goal or "Not recorded",
                    "score": r.score, "data": data}

        a, b = pack(by_id[a_id]), pack(by_id[b_id])
    finally:
        db.close()

    delta = None
    if a["score"] is not None and b["score"] is not None:
        delta = b["score"] - a["score"]

    diff = {
        "new_skills": _only_in_first(b["data"].get("skills", []), a["data"].get("skills", [])),
        "lost_skills": _only_in_first(a["data"].get("skills", []), b["data"].get("skills", [])),
        "closed_gaps": _only_in_first(a["data"].get("missing_skills", []), b["data"].get("missing_skills", [])),
        "new_gaps": _only_in_first(b["data"].get("missing_skills", []), a["data"].get("missing_skills", [])),
    }
    return render_template("compare.html", a=a, b=b, delta=delta, diff=diff)


# Logout
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


@app.errorhandler(429)
def too_many_requests(e):
    return render_template(
        "error.html",
        message="Too many requests. Please wait a bit and try again.",
    ), 429
    
from flask_wtf.csrf import CSRFError

@app.errorhandler(CSRFError)
def csrf_error(e):
    return render_template(
        "error.html",
        message="Your session expired or the form was invalid. Please go back, refresh the page and try again.",
    ), 400


@app.errorhandler(413)
def too_large(e):
    return render_template("error.html", message="That file is too large (maximum 5 MB)."), 413


@app.after_request
def set_security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
    )
    if os.getenv("COOKIE_SECURE") == "1":
        resp.headers["Strict-Transport-Security"] = "max-age=31536000"
    return resp

if __name__ == "__main__":
    # Debug mode controlled by FLASK_DEBUG env var (optional)
    debug_mode = os.getenv("FLASK_DEBUG") == "1"
    app.run(debug=debug_mode)