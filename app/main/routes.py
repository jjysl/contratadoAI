from flask import Blueprint, render_template, request, redirect, url_for, flash, session, make_response
from flask_login import current_user
from app.extensions import db
from app.models import ResumeAnalysis
from app.utils.analyzer import analyze_resume, allowed_file, extract_text_from_upload

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    trial_count = int(request.cookies.get("trial_count", "0") or 0)
    theme = request.cookies.get("contratado_theme", "dark")
    return render_template("index.html", trial_count=trial_count, theme=theme)


@main_bp.route("/tema/<theme>", methods=["GET", "POST"])
def set_theme(theme):
    if theme not in ["dark", "light"]:
        theme = "dark"
    response = redirect(request.referrer or url_for("main.index"))
    response.set_cookie("contratado_theme", theme, max_age=60 * 60 * 24 * 90, samesite="Lax")
    flash("Preferência visual salva em cookie.", "success")
    return response


@main_bp.route("/analyze", methods=["POST"])
def analyze():
    resume_text = request.form.get("resume_text", "").strip()
    uploaded_file = request.files.get("resume_file")

    if uploaded_file and uploaded_file.filename:
        if not allowed_file(uploaded_file.filename):
            flash("Envie um arquivo .txt, .pdf ou .docx.", "danger")
            return redirect(url_for("main.index"))
        resume_text = extract_text_from_upload(uploaded_file).strip()

    if len(resume_text) < 40:
        flash("Cole ou envie um currículo com mais detalhes para gerar a análise.", "warning")
        return redirect(url_for("main.index"))

    result = analyze_resume(resume_text)
    title = f"Análise de {result['candidate_name']}"

    saved_analysis = None
    if current_user.is_authenticated:
        saved_analysis = ResumeAnalysis(
            user_id=current_user.id,
            title=title,
            candidate_name=result["candidate_name"],
            resume_text=resume_text,
            score=result["score"],
            strengths="\n".join(result["strengths"]),
            weaknesses="\n".join(result["weaknesses"]),
        )
        db.session.add(saved_analysis)
        db.session.commit()
    else:
        session["guest_analysis"] = {
            "title": title,
            "candidate_name": result["candidate_name"],
            "resume_text": resume_text[:12000],
            "score": result["score"],
            "strengths": result["strengths"],
            "weaknesses": result["weaknesses"],
        }

    trial_count = int(request.cookies.get("trial_count", "0") or 0) + 1
    response = make_response(render_template("result.html", result=result, saved_analysis=saved_analysis))
    response.set_cookie("trial_count", str(trial_count), max_age=60 * 60 * 24 * 30, samesite="Lax")
    return response
