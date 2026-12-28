from flask import Blueprint, jsonify, render_template, request

from app.converter import SUPPORTED_CURRENCIES, ConversionError, convert

bp = Blueprint("api", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/health")
def health():
    return jsonify(status="ok")


@bp.get("/currencies")
def currencies():
    return jsonify(currencies=sorted(SUPPORTED_CURRENCIES))


@bp.post("/convert")
def convert_currency():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify(error="Request body must be JSON"), 400

    missing = [key for key in ("amount", "from", "to") if key not in data]
    if missing:
        return jsonify(error=f"Missing required fields: {', '.join(missing)}"), 400

    try:
        amount = float(data["amount"])
    except (TypeError, ValueError):
        return jsonify(error="amount must be a number"), 400

    from_currency = data["from"]
    to_currency = data["to"]
    if not isinstance(from_currency, str) or not isinstance(to_currency, str):
        return jsonify(error="from and to must be currency codes"), 400

    try:
        result, rate = convert(amount, from_currency, to_currency)
    except ConversionError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify(
        {
            "amount": amount,
            "from": from_currency.upper(),
            "to": to_currency.upper(),
            "rate": rate,
            "result": result,
        }
    )
