"""Functional energy calculation tools for WattWise PH (SDG 7)."""


# Approximate Philippine grid emission factor (kg CO2 per kWh) for educational estimates.
PH_GRID_CO2_KG_PER_KWH = 0.70
# Typical Philippine rooftop solar yield (kWh per kWp per month, accounting for losses).
PH_SOLAR_KWH_PER_KW_MONTH = 120.0


def estimate_appliance_cost(
    appliance_name: str,
    watts: float,
    hours_per_day: float,
    rate_php_per_kwh: float = 13.5,
) -> dict:
    """Estimate daily, monthly, and annual electricity consumption and peso cost."""
    daily_kwh = (watts / 1000.0) * hours_per_day
    monthly_kwh = daily_kwh * 30.0
    annual_kwh = daily_kwh * 365.0
    monthly_cost_php = monthly_kwh * rate_php_per_kwh
    annual_cost_php = annual_kwh * rate_php_per_kwh
    annual_co2_kg = annual_kwh * PH_GRID_CO2_KG_PER_KWH

    return {
        "appliance": appliance_name,
        "watts": round(watts, 2),
        "hours_per_day": round(hours_per_day, 2),
        "rate_php_per_kwh": round(rate_php_per_kwh, 2),
        "daily_kwh": round(daily_kwh, 2),
        "monthly_kwh": round(monthly_kwh, 2),
        "monthly_cost_php": round(monthly_cost_php, 2),
        "annual_cost_php": round(annual_cost_php, 2),
        "estimated_annual_co2_kg": round(annual_co2_kg, 1),
        "note": "Educational estimate based on 30 days/month; actual bills vary by utility tariff and usage.",
    }


def compare_appliance_upgrade(
    current_watts: float,
    upgrade_watts: float,
    hours_per_day: float,
    rate_php_per_kwh: float = 13.5,
) -> dict:
    """Compare energy use and peso savings when upgrading to a lower-wattage appliance."""
    current_monthly_kwh = (current_watts / 1000.0) * hours_per_day * 30.0
    upgrade_monthly_kwh = (upgrade_watts / 1000.0) * hours_per_day * 30.0
    monthly_kwh_saved = current_monthly_kwh - upgrade_monthly_kwh
    monthly_savings_php = monthly_kwh_saved * rate_php_per_kwh
    annual_savings_php = monthly_savings_php * 12.0
    percent_reduction = (
        (monthly_kwh_saved / current_monthly_kwh) * 100.0
        if current_monthly_kwh > 0
        else 0.0
    )
    annual_co2_saved_kg = monthly_kwh_saved * 12.0 * PH_GRID_CO2_KG_PER_KWH

    return {
        "current_watts": round(current_watts, 2),
        "upgrade_watts": round(upgrade_watts, 2),
        "hours_per_day": round(hours_per_day, 2),
        "rate_php_per_kwh": round(rate_php_per_kwh, 2),
        "monthly_kwh_saved": round(monthly_kwh_saved, 2),
        "monthly_savings_php": round(monthly_savings_php, 2),
        "annual_savings_php": round(annual_savings_php, 2),
        "percent_reduction": round(percent_reduction, 1),
        "estimated_annual_co2_saved_kg": round(annual_co2_saved_kg, 1),
    }


def estimate_solar_sizing(
    monthly_bill_php: float,
    rate_php_per_kwh: float = 13.5,
    daytime_usage_share: float = 0.6,
) -> dict:
    """Estimate rooftop solar PV system size, monthly savings, and rough payback period."""
    estimated_monthly_kwh = monthly_bill_php / rate_php_per_kwh
    target_solar_kwh = estimated_monthly_kwh * daytime_usage_share
    raw_kw = target_solar_kwh / PH_SOLAR_KWH_PER_KW_MONTH
    recommended_kw = max(1.0, round(raw_kw * 2.0) / 2.0)

    ra9513_net_metering_eligible = recommended_kw <= 100.0
    estimated_solar_kwh_month = recommended_kw * PH_SOLAR_KWH_PER_KW_MONTH
    estimated_monthly_savings_php = min(
        monthly_bill_php * 0.85,
        estimated_solar_kwh_month * rate_php_per_kwh,
    )

    # Rough Philippine residential grid-tied turnkey range (~PHP 50,000 - 70,000 per kWp).
    est_cost_low_php = recommended_kw * 50000.0
    est_cost_high_php = recommended_kw * 70000.0
    annual_savings_php = estimated_monthly_savings_php * 12.0
    payback_low_years = est_cost_low_php / annual_savings_php if annual_savings_php > 0 else 0.0
    payback_high_years = est_cost_high_php / annual_savings_php if annual_savings_php > 0 else 0.0

    return {
        "monthly_bill_php": round(monthly_bill_php, 2),
        "estimated_monthly_kwh": round(estimated_monthly_kwh, 1),
        "recommended_solar_kw": recommended_kw,
        "ra9513_net_metering_eligible_under_100kw": ra9513_net_metering_eligible,
        "estimated_monthly_savings_php": round(estimated_monthly_savings_php, 2),
        "estimated_system_cost_range_php": [round(est_cost_low_php), round(est_cost_high_php)],
        "estimated_payback_years_range": [round(payback_low_years, 1), round(payback_high_years, 1)],
        "note": "Preliminary estimate only. Consult an accredited solar contractor and your Distribution Utility for site assessment.",
    }
