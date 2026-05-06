from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models import ResumeAnalysis
from app.utils.analyzer import analyze_resume


dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/app")


def get_analysis_or_404(analysis_id):
    analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
    if not analysis:
        abort(404)
    return analysis


@dashboard_bp.route("/")
@login_required
def home():
    analyses = ResumeAnalysis.query.filter_by(user_id=current_user.id).order_by(ResumeAnalysis.created_at.desc()).all()
    return render_template("dashboard/home.html", analyses=analyses)


@dashboard_bp.route("/analises/nova", methods=["GET", "POST"])
@login_required
def new_analysis():
    if request.method == "POST":
        title = request.form.get("title", "Nova análise").strip() or "Nova análise"
        resume_text = request.form.get("resume_text", "").strip()
        if len(resume_text) < 40:
            flash("Informe um currículo com mais detalhes.", "warning")
            return render_template("dashboard/form.html", analysis=None)

        result = analyze_resume(resume_text)
        analysis = ResumeAnalysis(
            user_id=current_user.id,
            title=title,
            candidate_name=result["candidate_name"],
            resume_text=resume_text,
            score=result["score"],
            strengths="\n".join(result["strengths"]),
            weaknesses="\n".join(result["weaknesses"]),
        )
        db.session.add(analysis)
        db.session.commit()
        flash("Análise criada.", "success")
        return redirect(url_for("dashboard.view_analysis", analysis_id=analysis.id))

    return render_template("dashboard/form.html", analysis=None)


@dashboard_bp.route("/analises/<int:analysis_id>")
@login_required
def view_analysis(analysis_id):
    analysis = get_analysis_or_404(analysis_id)
    return render_template("dashboard/detail.html", analysis=analysis)


@dashboard_bp.route("/analises/<int:analysis_id>/editar", methods=["GET", "POST"])
@login_required
def edit_analysis(analysis_id):
    analysis = get_analysis_or_404(analysis_id)
    if request.method == "POST":
        analysis.title = request.form.get("title", analysis.title).strip() or analysis.title
        analysis.resume_text = request.form.get("resume_text", analysis.resume_text).strip() or analysis.resume_text
        result = analyze_resume(analysis.resume_text)
        analysis.candidate_name = result["candidate_name"]
        analysis.score = result["score"]
        analysis.strengths = "\n".join(result["strengths"])
        analysis.weaknesses = "\n".join(result["weaknesses"])
        db.session.commit()
        flash("Análise atualizada.", "success")
        return redirect(url_for("dashboard.view_analysis", analysis_id=analysis.id))

    return render_template("dashboard/form.html", analysis=analysis)


@dashboard_bp.route("/analises/<int:analysis_id>/excluir", methods=["POST"])
@login_required
def delete_analysis(analysis_id):
    analysis = get_analysis_or_404(analysis_id)
    db.session.delete(analysis)
    db.session.commit()
    flash("Análise excluída.", "success")
    return redirect(url_for("dashboard.home"))
