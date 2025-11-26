import locale

# We use a simple helper for currency formatting; it formats with thousands separators and two decimals.
# For more advanced locale-aware formatting, replace with Babel if needed.


def format_currency(value, currency='DZD', use_grouping=True):
    try:
        value = float(value)
    except Exception:
        value = 0.0
    # Format with thousands separators and two decimals
    if use_grouping:
        formatted = f"{value:,.2f}"
    else:
        formatted = f"{value:.2f}"
    return f"{formatted} {currency}"
