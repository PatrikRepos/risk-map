"""
Synthetic insurance pricing data generator for multiple risk types.
Creates deterministic pricing deviation data for demonstration purposes.

Supported risk types:
- Fire: fire damage coverage
- Water: flood and water damage coverage
- Storm: storm and wind damage coverage

The pricing model:
- Base tariff: insurance without specific risk coverage
- Risk tariff: insurance with specific risk coverage
- Risk premium %: percentage increase from base to risk tariff
- Deviation: our risk premium % vs competitor risk premium %
"""

import random
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List

from data.germany_plz_coords import PLZ_COORDINATES


class RiskType(Enum):
    FIRE = "fire"
    WATER = "water"
    STORM = "storm"


@dataclass
class PLZPricingData:
    """Pricing data for a single PLZ."""
    plz: str
    latitude: float
    longitude: float
    region_name: str
    risk_type: RiskType
    # Base tariff (without specific risk)
    company_base_tariff: float
    competitor_base_tariff: float
    # Risk tariff (with specific risk)
    company_risk_tariff: float
    competitor_risk_tariff: float
    # Risk premium percentage (increase from base to risk)
    company_risk_premium_percent: float
    competitor_risk_premium_percent: float
    # Deviation: our risk premium % minus competitor risk premium %
    deviation_percent: float


# Seed for reproducible data
RANDOM_SEED = 42


def _calculate_fire_premium_deviation(
    lat: float,
    lon: float,
    plz: str,
    region_name: str
) -> tuple[float, float, float]:
    """
    Calculate fire premium percentages for company and competitors.
    Returns (company_fire_premium_%, competitor_fire_premium_%, deviation_%).

    Fire premium % = how much more expensive the fire tariff is vs base tariff.
    Deviation = our fire premium % - competitor fire premium %
    """
    random.seed(hash(plz) + RANDOM_SEED)

    # Base fire premium percentage (typically 15-35% increase for fire coverage)
    base_fire_premium = 25.0

    # Regional adjustments for fire risk
    regional_adjustment = 0.0

    # Major city adjustments (higher density = higher fire risk premium)
    major_cities = {
        "Berlin": 4.0,
        "Muenchen": 6.0,
        "Hamburg": 3.0,
        "Koeln": 2.5,
        "Frankfurt": 5.0,
        "Duesseldorf": 3.5,
        "Stuttgart": 4.5,
        "Dresden": -2.5,
        "Leipzig": -1.5,
        "Nuernberg": 2.0,
    }

    for city, adjustment in major_cities.items():
        if city in region_name:
            regional_adjustment += adjustment
            break

    # Regional patterns based on PLZ prefix
    plz_prefix = plz[0]
    regional_patterns = {
        "0": -4.0,   # East Germany - lower fire risk premium
        "1": 2.5,    # Berlin area
        "2": 1.0,    # North Germany
        "3": -1.0,   # Lower Saxony
        "4": 2.0,    # Ruhr area - industrial
        "5": 1.5,    # Rhineland
        "6": 3.0,    # Frankfurt region
        "7": 2.5,    # Stuttgart region
        "8": 4.0,    # Munich region - highest
        "9": 0.5,    # Franconia
    }
    regional_adjustment += regional_patterns.get(plz_prefix, 0.0)

    # Local variation
    local_variation = random.gauss(mu=0, sigma=2.5)
    regional_adjustment += local_variation

    # Industrial areas have higher fire risk
    industrial_keywords = ["Hafen", "Industrie", "Gewerbe", "Werk"]
    if any(kw in region_name for kw in industrial_keywords):
        regional_adjustment += random.uniform(1.5, 4.0)

    # Old town areas (older buildings = higher fire risk)
    if "Altstadt" in region_name or "Alt-" in region_name:
        regional_adjustment += random.uniform(1.0, 3.0)

    # Calculate competitor fire premium (market average)
    competitor_fire_premium = base_fire_premium + regional_adjustment
    competitor_fire_premium = max(10.0, min(45.0, competitor_fire_premium))

    # Our company's deviation from competitor
    # This represents our pricing strategy vs market
    company_deviation = random.gauss(mu=0, sigma=8)

    # Add some systematic bias based on region
    if plz_prefix in ["8", "7", "6"]:  # Southern Germany - we price higher
        company_deviation += random.uniform(2, 8)
    elif plz_prefix in ["0", "1"]:  # Eastern Germany - we price lower
        company_deviation += random.uniform(-8, -2)

    company_deviation = max(-30.0, min(30.0, company_deviation))

    # Our fire premium
    company_fire_premium = competitor_fire_premium + company_deviation
    company_fire_premium = max(10.0, min(50.0, company_fire_premium))

    # Recalculate actual deviation
    actual_deviation = company_fire_premium - competitor_fire_premium

    return (
        round(company_fire_premium, 2),
        round(competitor_fire_premium, 2),
        round(actual_deviation, 2)
    )


def _calculate_water_premium_deviation(
    lat: float,
    lon: float,
    plz: str,
    region_name: str
) -> tuple[float, float, float]:
    """
    Calculate water/flood premium percentages for company and competitors.
    Water risk is higher near rivers, in flood plains, and in northern coastal areas.
    """
    random.seed(hash(plz) + RANDOM_SEED + 1000)

    # Base water premium percentage
    base_water_premium = 20.0

    # Regional adjustments for water/flood risk
    regional_adjustment = 0.0

    # Major city adjustments (cities near rivers have higher water risk)
    major_cities = {
        "Hamburg": 8.0,    # Near Elbe, coastal
        "Koeln": 6.0,      # On Rhine
        "Dresden": 5.0,    # On Elbe
        "Frankfurt": 4.0,  # On Main
        "Duesseldorf": 5.5,  # On Rhine
        "Bremen": 7.0,     # Near coast
        "Muenchen": -2.0,  # Higher elevation
        "Stuttgart": -3.0,  # Higher elevation
        "Nuernberg": -1.0,
        "Berlin": 1.0,
    }

    for city, adjustment in major_cities.items():
        if city in region_name:
            regional_adjustment += adjustment
            break

    # Regional patterns based on PLZ prefix
    plz_prefix = plz[0]
    regional_patterns = {
        "0": 3.0,    # East Germany - Elbe river basin
        "1": 1.0,    # Berlin area
        "2": 6.0,    # North Germany - coastal, high flood risk
        "3": 2.0,    # Lower Saxony - Weser basin
        "4": 3.5,    # Ruhr area - Rhine tributaries
        "5": 4.0,    # Rhineland - Rhine valley
        "6": 2.5,    # Frankfurt region - Main river
        "7": -2.0,   # Stuttgart region - higher elevation
        "8": -3.0,   # Munich region - Alpine foothills, less flood risk
        "9": 0.0,    # Franconia - mixed
    }
    regional_adjustment += regional_patterns.get(plz_prefix, 0.0)

    # Local variation
    local_variation = random.gauss(mu=0, sigma=3.0)
    regional_adjustment += local_variation

    # Areas near water have higher flood risk
    water_keywords = ["Hafen", "Ufer", "See", "Fluss", "Kanal", "Strand"]
    if any(kw in region_name for kw in water_keywords):
        regional_adjustment += random.uniform(3.0, 7.0)

    # Low-lying areas keywords
    if "Niederung" in region_name or "Tal" in region_name:
        regional_adjustment += random.uniform(2.0, 5.0)

    # Calculate competitor water premium (market average)
    competitor_water_premium = base_water_premium + regional_adjustment
    competitor_water_premium = max(8.0, min(50.0, competitor_water_premium))

    # Our company's deviation from competitor
    company_deviation = random.gauss(mu=0, sigma=7)

    # Systematic bias: we price lower in high-risk areas (competitive strategy)
    if plz_prefix in ["2", "5", "4"]:  # Coastal and Rhine areas
        company_deviation += random.uniform(-6, 2)
    elif plz_prefix in ["8", "7"]:  # Southern Germany - we price higher
        company_deviation += random.uniform(0, 6)

    company_deviation = max(-30.0, min(30.0, company_deviation))

    company_water_premium = competitor_water_premium + company_deviation
    company_water_premium = max(8.0, min(55.0, company_water_premium))

    actual_deviation = company_water_premium - competitor_water_premium

    return (
        round(company_water_premium, 2),
        round(competitor_water_premium, 2),
        round(actual_deviation, 2)
    )


def _calculate_storm_premium_deviation(
    lat: float,
    lon: float,
    plz: str,
    region_name: str
) -> tuple[float, float, float]:
    """
    Calculate storm/wind premium percentages for company and competitors.
    Storm risk is higher in coastal areas and exposed elevated regions.
    """
    random.seed(hash(plz) + RANDOM_SEED + 2000)

    # Base storm premium percentage
    base_storm_premium = 18.0

    # Regional adjustments for storm risk
    regional_adjustment = 0.0

    # Major city adjustments
    major_cities = {
        "Hamburg": 7.0,     # Coastal, high storm risk
        "Bremen": 6.5,      # Near coast
        "Koeln": 2.0,       # Inland but Rhine corridor
        "Muenchen": 3.0,    # Foehn winds from Alps
        "Berlin": 0.5,      # Inland, moderate
        "Frankfurt": 1.5,   # Inland
        "Duesseldorf": 2.5, # Rhine corridor
        "Stuttgart": 1.0,   # Sheltered by hills
        "Dresden": 0.0,     # Inland
        "Nuernberg": -0.5,  # Sheltered
    }

    for city, adjustment in major_cities.items():
        if city in region_name:
            regional_adjustment += adjustment
            break

    # Regional patterns based on PLZ prefix
    plz_prefix = plz[0]
    regional_patterns = {
        "0": 1.0,    # East Germany - moderate
        "1": 1.5,    # Berlin area - moderate
        "2": 8.0,    # North Germany - coastal, highest storm risk
        "3": 3.0,    # Lower Saxony - North Sea influence
        "4": 2.5,    # Ruhr area - moderate
        "5": 2.0,    # Rhineland - Rhine corridor
        "6": 1.5,    # Frankfurt region
        "7": 2.0,    # Stuttgart region - some Alpine influence
        "8": 3.5,    # Munich region - Foehn storms from Alps
        "9": 0.5,    # Franconia - sheltered
    }
    regional_adjustment += regional_patterns.get(plz_prefix, 0.0)

    # Local variation
    local_variation = random.gauss(mu=0, sigma=2.5)
    regional_adjustment += local_variation

    # Exposed areas have higher storm risk
    exposed_keywords = ["Berg", "Hoehe", "Kamm", "Gipfel", "Kueste"]
    if any(kw in region_name for kw in exposed_keywords):
        regional_adjustment += random.uniform(2.0, 5.0)

    # Calculate competitor storm premium (market average)
    competitor_storm_premium = base_storm_premium + regional_adjustment
    competitor_storm_premium = max(8.0, min(45.0, competitor_storm_premium))

    # Our company's deviation from competitor
    company_deviation = random.gauss(mu=0, sigma=6)

    # Systematic bias: we are aggressive in northern coastal regions
    if plz_prefix in ["2", "3"]:  # Northern Germany
        company_deviation += random.uniform(-4, 4)
    elif plz_prefix in ["8"]:  # Bavaria - we price higher
        company_deviation += random.uniform(2, 8)

    company_deviation = max(-30.0, min(30.0, company_deviation))

    company_storm_premium = competitor_storm_premium + company_deviation
    company_storm_premium = max(8.0, min(50.0, company_storm_premium))

    actual_deviation = company_storm_premium - competitor_storm_premium

    return (
        round(company_storm_premium, 2),
        round(competitor_storm_premium, 2),
        round(actual_deviation, 2)
    )


def _calculate_premium_deviation(
    lat: float,
    lon: float,
    plz: str,
    region_name: str,
    risk_type: RiskType
) -> tuple[float, float, float]:
    """Dispatch to the appropriate risk type calculation."""
    calculators = {
        RiskType.FIRE: _calculate_fire_premium_deviation,
        RiskType.WATER: _calculate_water_premium_deviation,
        RiskType.STORM: _calculate_storm_premium_deviation,
    }
    return calculators[risk_type](lat=lat, lon=lon, plz=plz, region_name=region_name)


def _calculate_tariffs(
    company_risk_premium_percent: float,
    competitor_risk_premium_percent: float
) -> tuple[float, float, float, float]:
    """
    Calculate base and risk tariffs from risk premium percentages.
    Returns (company_base, company_risk, competitor_base, competitor_risk).
    """
    # Base tariffs (annual premium without risk coverage)
    random.seed(int(company_risk_premium_percent * 100))

    base_tariff = random.uniform(280, 380)  # EUR/year

    # Company tariffs
    company_base = round(base_tariff * random.uniform(0.95, 1.05), 2)
    company_risk = round(company_base * (1 + company_risk_premium_percent / 100), 2)

    # Competitor tariffs
    competitor_base = round(base_tariff * random.uniform(0.97, 1.03), 2)
    competitor_risk = round(competitor_base * (1 + competitor_risk_premium_percent / 100), 2)

    return company_base, company_risk, competitor_base, competitor_risk


def generate_all_pricing_data(risk_type: RiskType) -> List[PLZPricingData]:
    """Generate pricing data for all PLZ codes for a specific risk type."""
    pricing_data: List[PLZPricingData] = []

    for plz, (lat, lon, region_name) in PLZ_COORDINATES.items():
        company_risk_pct, competitor_risk_pct, deviation = _calculate_premium_deviation(
            lat=lat,
            lon=lon,
            plz=plz,
            region_name=region_name,
            risk_type=risk_type
        )

        company_base, company_risk, competitor_base, competitor_risk = _calculate_tariffs(
            company_risk_premium_percent=company_risk_pct,
            competitor_risk_premium_percent=competitor_risk_pct
        )

        pricing_data.append(PLZPricingData(
            plz=plz,
            latitude=lat,
            longitude=lon,
            region_name=region_name,
            risk_type=risk_type,
            company_base_tariff=company_base,
            competitor_base_tariff=competitor_base,
            company_risk_tariff=company_risk,
            competitor_risk_tariff=competitor_risk,
            company_risk_premium_percent=company_risk_pct,
            competitor_risk_premium_percent=competitor_risk_pct,
            deviation_percent=deviation
        ))

    return pricing_data


def get_pricing_data_by_plz(plz: str, risk_type: RiskType) -> PLZPricingData | None:
    """Get pricing data for a specific PLZ and risk type."""
    all_data = generate_all_pricing_data(risk_type=risk_type)
    for data in all_data:
        if data.plz == plz:
            return data
    return None


def get_terrain_data(risk_type: RiskType) -> Dict[str, List | str]:
    """
    Get data formatted for map visualization.
    Returns dict with lat, lon, z (deviation), and metadata.
    """
    all_data = generate_all_pricing_data(risk_type=risk_type)

    return {
        "lat": [d.latitude for d in all_data],
        "lon": [d.longitude for d in all_data],
        "z": [d.deviation_percent for d in all_data],
        "plz": [d.plz for d in all_data],
        "region": [d.region_name for d in all_data],
        "deviation": [d.deviation_percent for d in all_data],
        "company_risk_premium": [d.company_risk_premium_percent for d in all_data],
        "competitor_risk_premium": [d.competitor_risk_premium_percent for d in all_data],
        "risk_type": risk_type.value,
    }


def get_pricing_history(plz: str, risk_type: RiskType) -> Dict[str, List | str] | None:
    """
    Generate synthetic pricing history for a PLZ over the past 24 months.
    Returns monthly risk premium percentages for company, competitor average,
    and three individual competitors (A, B, C).
    """
    pricing_data = get_pricing_data_by_plz(plz=plz, risk_type=risk_type)
    if pricing_data is None:
        return None

    # Use different seed offsets per risk type for variety
    seed_offset = {RiskType.FIRE: 999, RiskType.WATER: 1999, RiskType.STORM: 2999}
    random.seed(hash(plz) + RANDOM_SEED + seed_offset[risk_type])

    # Current risk premium percentages
    current_company_pct = pricing_data.company_risk_premium_percent
    current_competitor_pct = pricing_data.competitor_risk_premium_percent

    # Individual competitor base offsets (some cheaper, some more expensive than average)
    competitor_a_offset = random.uniform(-3.0, 1.0)  # Tends to be cheaper
    competitor_b_offset = random.uniform(-1.0, 2.0)  # Close to average
    competitor_c_offset = random.uniform(0.0, 4.0)   # Tends to be more expensive

    # Generate 24 months of historical data
    months: List[str] = []
    company_premiums: List[float] = []
    competitor_avg_premiums: List[float] = []
    competitor_a_premiums: List[float] = []
    competitor_b_premiums: List[float] = []
    competitor_c_premiums: List[float] = []

    base_year = 2024
    base_month = 1

    for i in range(24):
        month_num = base_month + i
        year = base_year + (month_num - 1) // 12
        month = ((month_num - 1) % 12) + 1
        months.append(f"{year}-{month:02d}")

        # Historical premiums with trend and variation
        time_factor = i / 24
        trend_factor = 0.94 + (0.06 * time_factor)

        # Company premium
        company_var = random.gauss(mu=0, sigma=0.8)
        company_pct = current_company_pct * trend_factor + company_var
        company_premiums.append(round(company_pct, 2))

        # Individual competitors with their own variations
        comp_a_var = random.gauss(mu=0, sigma=0.6)
        comp_b_var = random.gauss(mu=0, sigma=0.7)
        comp_c_var = random.gauss(mu=0, sigma=0.5)

        comp_a_pct = (current_competitor_pct + competitor_a_offset) * trend_factor + comp_a_var
        comp_b_pct = (current_competitor_pct + competitor_b_offset) * trend_factor + comp_b_var
        comp_c_pct = (current_competitor_pct + competitor_c_offset) * trend_factor + comp_c_var

        competitor_a_premiums.append(round(comp_a_pct, 2))
        competitor_b_premiums.append(round(comp_b_pct, 2))
        competitor_c_premiums.append(round(comp_c_pct, 2))

        # Average of the three competitors
        avg_pct = (comp_a_pct + comp_b_pct + comp_c_pct) / 3
        competitor_avg_premiums.append(round(avg_pct, 2))

    return {
        "months": months,
        "company_premiums": company_premiums,
        "competitor_avg_premiums": competitor_avg_premiums,
        "competitor_a_premiums": competitor_a_premiums,
        "competitor_b_premiums": competitor_b_premiums,
        "competitor_c_premiums": competitor_c_premiums,
        "plz": plz,
        "region_name": pricing_data.region_name,
        "risk_type": risk_type.value,
    }
