"""
scripts/tax_utils.py
Shared CTC -> take-home calculation logic (new tax regime, EPF, professional tax).
Used by both 03_clean_merge.py (to compute Real-Wage Index for every scraped
listing) and the Streamlit app (to compute it live for a user's offer).

This is a simplified, illustrative model — see README.md for the assumptions
and caveats. It is not a certified payroll or tax-filing tool.
"""

from . import config as cfg


def slab_tax(taxable_income: float) -> float:
    """Apply the new-regime slab rates to a taxable income figure."""
    tax = 0.0
    prev = 0.0
    for limit, rate in cfg.NEW_REGIME_SLABS:
        if taxable_income > prev:
            amt = min(taxable_income, limit) - prev
            tax += amt * rate
            prev = limit
        else:
            break
    return tax


def compute_income_tax(taxable_income: float) -> float:
    """Slab tax, with Section 87A rebate + marginal relief, plus surcharge and cess."""
    tax = slab_tax(taxable_income)

    if taxable_income <= cfg.REBATE_THRESHOLD:
        tax = 0.0
    elif taxable_income <= cfg.MARGINAL_RELIEF_CEILING:
        tax = min(tax, taxable_income - cfg.REBATE_THRESHOLD)

    surcharge = 0.0
    if taxable_income > 20_000_000:
        surcharge = tax * 0.25
    elif taxable_income > 10_000_000:
        surcharge = tax * 0.15
    elif taxable_income > 5_000_000:
        surcharge = tax * 0.10

    cess = (tax + surcharge) * cfg.CESS_RATE
    return tax + surcharge + cess


def ctc_breakdown(ctc_annual: float, state: str) -> dict:
    """
    Full CTC -> take-home breakdown for one annual CTC figure (in rupees).

    Returns a dict with every intermediate line so callers (ETL script or
    Streamlit UI) can render a full ledger, not just the final number.
    """
    basic = ctc_annual * cfg.BASIC_PCT_OF_CTC
    employer_epf = basic * cfg.EMPLOYER_EPF_PCT_OF_BASIC
    gratuity = basic * cfg.GRATUITY_PCT_OF_BASIC
    gross_taxable = ctc_annual - employer_epf - gratuity
    taxable_income = max(0.0, gross_taxable - cfg.STANDARD_DEDUCTION)
    income_tax = compute_income_tax(taxable_income)
    employee_epf = basic * cfg.EMPLOYEE_EPF_PCT_OF_BASIC
    professional_tax = cfg.PROFESSIONAL_TAX_ANNUAL if state in cfg.STATES_WITH_PROFESSIONAL_TAX else 0.0
    net_annual = gross_taxable - income_tax - employee_epf - professional_tax

    return {
        "ctc_annual": ctc_annual,
        "basic": basic,
        "employer_epf": employer_epf,
        "gratuity": gratuity,
        "gross_taxable": gross_taxable,
        "taxable_income": taxable_income,
        "income_tax": income_tax,
        "employee_epf": employee_epf,
        "professional_tax": professional_tax,
        "net_annual": net_annual,
        "net_monthly": net_annual / 12,
    }


def real_wage_index(net_monthly: float, city_col_index: float) -> float:
    """
    Adjust a nominal monthly take-home by a city's cost-of-living index
    (national average = 100) to get its purchasing power at the national
    average cost of living.
    """
    return net_monthly / (city_col_index / 100)


def equivalent_value_in_city(net_monthly: float, from_col_index: float, to_col_index: float) -> float:
    """
    Holding take-home fixed, what is it worth (in real terms) if you carried
    it from one city's cost-of-living index to another's?
    """
    return net_monthly * (from_col_index / to_col_index)
