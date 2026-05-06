from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models import User, ResumeAnalysis


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 6:
            flash("Preencha nome, e-mail e uma senha com pelo menos 6 caracteres.", "warning")
            return render_template("auth/register.html")

        if User.query.filter_by(email=email).first():
            flash("Esse e-mail já está cadastrado.", "danger")
            return render_template("auth/register.html")

        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)

        guest = session.pop("guest_analysis", None)
        if guest:
            saved = ResumeAnalysis(
                user_id=user.id,
                title=guest["title"],
                candidate_name=guest["candidate_name"],
                resume_text=guest["resume_text"],
                score=guest["score"],
                strengths="\n".join(guest["strengths"]),
                weaknesses="\n".join(guest["weaknesses"]),
            )
            db.session.add(saved)
            db.session.commit()
            flash("Conta criada e análise gratuita salva no seu histórico.", "success")
        else:
            flash("Conta criada com sucesso.", "success")

        return redirect(url_for("dashboard.home"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("E-mail ou senha inválidos.", "danger")
            return render_template("auth/login.html")

        login_user(user)
        flash("Login realizado.", "success")
        next_page = request.args.get("next")
        return redirect(next_page or url_for("dashboard.home"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Você saiu da conta.", "success")
    return redirect(url_for("main.index"))
