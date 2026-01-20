"""
Flask application for insurance risk terrain map visualization.
Supports fire, water, and storm risk types.
"""

from flask import Flask, Response, jsonify, render_template, request

from data.synthetic_plz_data import (
    RiskType,
    generate_all_pricing_data,
    get_pricing_data_by_plz,
    get_pricing_history,
    get_terrain_data,
)

app = Flask(__name__)


@app.route("/")
def index() -> str:
    """Serve the main visualization page."""
    return render_template("index.html")


def _parse_risk_type(risk_type_str: str | None) -> RiskType:
    """Parse risk type from string, defaulting to fire."""
    if risk_type_str is None:
        return RiskType.FIRE
    risk_type_str = risk_type_str.lower()
    risk_type_map = {
        "fire": RiskType.FIRE,
        "water": RiskType.WATER,
        "storm": RiskType.STORM,
    }
    if risk_type_str not in risk_type_map:
        raise ValueError(f"Invalid risk type: {risk_type_str}")
    return risk_type_map[risk_type_str]


@app.route("/api/terrain-data")
def terrain_data() -> Response | tuple[Response, int]:
    """
    Return terrain data for map visualization.
    Includes lat, lon, deviation, and hover info.
    Query param: risk_type (fire, water, storm)
    """
    risk_type_str = request.args.get("risk_type")
    try:
        risk_type = _parse_risk_type(risk_type_str=risk_type_str)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    data = get_terrain_data(risk_type=risk_type)
    return jsonify(data)


@app.route("/api/plz/<plz_code>")
def plz_detail(plz_code: str) -> tuple[Response, int]:
    """
    Return detailed pricing breakdown for a specific PLZ code.
    Shows risk premium percentages and tariff comparison.
    Query param: risk_type (fire, water, storm)
    """
    risk_type_str = request.args.get("risk_type")
    try:
        risk_type = _parse_risk_type(risk_type_str=risk_type_str)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    pricing_data = get_pricing_data_by_plz(plz=plz_code, risk_type=risk_type)

    if pricing_data is None:
        return jsonify({"error": f"PLZ {plz_code} not found"}), 404

    return jsonify({
        "plz": pricing_data.plz,
        "region_name": pricing_data.region_name,
        "latitude": pricing_data.latitude,
        "longitude": pricing_data.longitude,
        "risk_type": pricing_data.risk_type.value,
        # Risk premium percentages (tariff with risk vs without)
        "company_risk_premium_percent": pricing_data.company_risk_premium_percent,
        "competitor_risk_premium_percent": pricing_data.competitor_risk_premium_percent,
        "deviation_percent": pricing_data.deviation_percent,
        # Actual tariffs for reference
        "company_base_tariff": pricing_data.company_base_tariff,
        "company_risk_tariff": pricing_data.company_risk_tariff,
        "competitor_base_tariff": pricing_data.competitor_base_tariff,
        "competitor_risk_tariff": pricing_data.competitor_risk_tariff,
    }), 200


@app.route("/api/summary")
def summary() -> Response | tuple[Response, int]:
    """Return summary statistics for the dataset.
    Query param: risk_type (fire, water, storm)
    """
    risk_type_str = request.args.get("risk_type")
    try:
        risk_type = _parse_risk_type(risk_type_str=risk_type_str)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    all_data = generate_all_pricing_data(risk_type=risk_type)

    deviations = [d.deviation_percent for d in all_data]
    company_premiums = [d.company_risk_premium_percent for d in all_data]

    return jsonify({
        "total_plz_codes": len(all_data),
        "risk_type": risk_type.value,
        "deviation_min": min(deviations),
        "deviation_max": max(deviations),
        "deviation_avg": sum(deviations) / len(deviations),
        "premium_min": min(company_premiums),
        "premium_max": max(company_premiums),
        "premium_avg": sum(company_premiums) / len(company_premiums),
    })


@app.route("/api/plz/<plz_code>/history")
def plz_history(plz_code: str) -> tuple[Response, int]:
    """Return pricing history for a specific PLZ code.
    Query param: risk_type (fire, water, storm)
    """
    risk_type_str = request.args.get("risk_type")
    try:
        risk_type = _parse_risk_type(risk_type_str=risk_type_str)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    history = get_pricing_history(plz=plz_code, risk_type=risk_type)

    if history is None:
        return jsonify({"error": f"PLZ {plz_code} not found"}), 404

    return jsonify(history), 200


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
