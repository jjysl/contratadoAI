from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models import PremiumPurchase


premium_bp = Blueprint("premium", __name__, url_prefix="/premium")


def brl(cents):
    return f"R$ {cents / 100:.2f}".replace(".", ",")


@premium_bp.app_template_filter("brl")
def brl_filter(cents):
    return brl(cents)


@premium_bp.route("/")
def plans():
    price_cents = current_app.config["PREMIUM_PRICE_CENTS"]
    return render_template("premium/plans.html", price_cents=price_cents)


@premium_bp.route("/checkout")
@login_required
def checkout():
    price_cents = current_app.config["PREMIUM_PRICE_CENTS"]
    return render_template(
        "premium/checkout.html",
        price_cents=price_cents,
        secure_mode=current_app.config["SECURE_CHECKOUT"],
    )


@premium_bp.route("/comprar", methods=["POST"])
@login_required
def purchase():
    plan = request.form.get("plan", "pro")

    if current_app.config["SECURE_CHECKOUT"]:
        # CORREÇÃO: preço vem do servidor. O valor enviado pelo navegador é ignorado.
        price_cents = current_app.config["PREMIUM_PRICE_CENTS"]
    else:
        # VULNERABILIDADE DIDÁTICA: o backend confia no preço vindo do cliente.
        # Um usuário pode alterar esse hidden input no DevTools e pagar R$0,01.
        price_cents = int(request.form.get("price_cents", current_app.config["PREMIUM_PRICE_CENTS"]))

    if price_cents <= 0:
        flash("Preço inválido.", "danger")
        return redirect(url_for("premium.checkout"))

    purchase = PremiumPurchase(
        user_id=current_user.id,
        plan=plan,
        paid_cents=price_cents,
        secure_mode=current_app.config["SECURE_CHECKOUT"],
    )
    current_user.is_premium = True
    db.session.add(purchase)
    db.session.commit()

    if current_app.config["SECURE_CHECKOUT"]:
        flash(f"Compra registrada com validação segura no servidor: {brl(price_cents)}.", "success")
    else:
        flash(f"Compra registrada no modo vulnerável por {brl(price_cents)}.", "warning")

    return redirect(url_for("dashboard.home"))
