"""ISO 3166-1 alpha-2 country code -> ISO 4217 currency code.

Kept as a static table on purpose: it almost never changes, so calling another
API for it would add latency and one more point of failure for no benefit.
"""

# fmt: off
COUNTRY_CURRENCY: dict[str, str] = {
    # Gulf & Middle East
    "SA": "SAR", "AE": "AED", "KW": "KWD", "QA": "QAR", "BH": "BHD", "OM": "OMR",
    "YE": "YER", "JO": "JOD", "LB": "LBP", "SY": "SYP", "IQ": "IQD", "IR": "IRR",
    "IL": "ILS", "PS": "ILS", "TR": "TRY", "CY": "EUR",
    # North Africa
    "EG": "EGP", "LY": "LYD", "TN": "TND", "DZ": "DZD", "MA": "MAD", "SD": "SDG",
    "MR": "MRU", "EH": "MAD",
    # Sub-Saharan Africa
    "NG": "NGN", "GH": "GHS", "KE": "KES", "TZ": "TZS", "UG": "UGX", "RW": "RWF",
    "BI": "BIF", "ET": "ETB", "ER": "ERN", "DJ": "DJF", "SO": "SOS", "SS": "SSP",
    "ZA": "ZAR", "NA": "NAD", "BW": "BWP", "ZW": "ZWL", "ZM": "ZMW", "MW": "MWK",
    "MZ": "MZN", "AO": "AOA", "CD": "CDF", "CG": "XAF", "CM": "XAF", "CF": "XAF",
    "TD": "XAF", "GA": "XAF", "GQ": "XAF", "SN": "XOF", "CI": "XOF", "ML": "XOF",
    "BF": "XOF", "NE": "XOF", "TG": "XOF", "BJ": "XOF", "GW": "XOF", "GN": "GNF",
    "SL": "SLE", "LR": "LRD", "GM": "GMD", "CV": "CVE", "ST": "STN", "MG": "MGA",
    "MU": "MUR", "SC": "SCR", "KM": "KMF", "LS": "LSL", "SZ": "SZL",
    # Europe (Eurozone)
    "DE": "EUR", "FR": "EUR", "IT": "EUR", "ES": "EUR", "PT": "EUR", "NL": "EUR",
    "BE": "EUR", "LU": "EUR", "IE": "EUR", "AT": "EUR", "FI": "EUR", "GR": "EUR",
    "SK": "EUR", "SI": "EUR", "EE": "EUR", "LV": "EUR", "LT": "EUR", "MT": "EUR",
    "HR": "EUR", "MC": "EUR", "SM": "EUR", "VA": "EUR", "AD": "EUR", "ME": "EUR",
    "XK": "EUR",
    # Europe (other)
    "GB": "GBP", "CH": "CHF", "LI": "CHF", "NO": "NOK", "SE": "SEK", "DK": "DKK",
    "IS": "ISK", "PL": "PLN", "CZ": "CZK", "HU": "HUF", "RO": "RON", "BG": "BGN",
    "RS": "RSD", "BA": "BAM", "MK": "MKD", "AL": "ALL", "MD": "MDL", "UA": "UAH",
    "BY": "BYN", "RU": "RUB", "GE": "GEL", "AM": "AMD", "AZ": "AZN", "GI": "GIP",
    "FO": "DKK", "GL": "DKK", "IM": "GBP", "JE": "GBP", "GG": "GBP",
    # Asia
    "CN": "CNY", "JP": "JPY", "KR": "KRW", "KP": "KPW", "IN": "INR", "PK": "PKR",
    "BD": "BDT", "LK": "LKR", "NP": "NPR", "BT": "BTN", "MV": "MVR", "AF": "AFN",
    "ID": "IDR", "MY": "MYR", "SG": "SGD", "TH": "THB", "VN": "VND", "PH": "PHP",
    "MM": "MMK", "KH": "KHR", "LA": "LAK", "BN": "BND", "TL": "USD", "MN": "MNT",
    "HK": "HKD", "MO": "MOP", "TW": "TWD", "KZ": "KZT", "UZ": "UZS", "KG": "KGS",
    "TJ": "TJS", "TM": "TMT",
    # Americas
    "US": "USD", "CA": "CAD", "MX": "MXN", "BR": "BRL", "AR": "ARS", "CL": "CLP",
    "CO": "COP", "PE": "PEN", "VE": "VES", "UY": "UYU", "PY": "PYG", "BO": "BOB",
    "EC": "USD", "SV": "USD", "PA": "PAB", "CR": "CRC", "GT": "GTQ", "HN": "HNL",
    "NI": "NIO", "BZ": "BZD", "CU": "CUP", "DO": "DOP", "HT": "HTG", "JM": "JMD",
    "TT": "TTD", "BS": "BSD", "BB": "BBD", "GY": "GYD", "SR": "SRD", "PR": "USD",
    "AG": "XCD", "DM": "XCD", "GD": "XCD", "KN": "XCD", "LC": "XCD", "VC": "XCD",
    "AW": "AWG", "CW": "ANG", "KY": "KYD", "BM": "BMD",
    # Oceania
    "AU": "AUD", "NZ": "NZD", "FJ": "FJD", "PG": "PGK", "SB": "SBD", "VU": "VUV",
    "WS": "WST", "TO": "TOP", "KI": "AUD", "TV": "AUD", "NR": "AUD", "FM": "USD",
    "MH": "USD", "PW": "USD", "NC": "XPF", "PF": "XPF",
}
# fmt: on

SUPPORTED_CURRENCIES: frozenset[str] = frozenset(COUNTRY_CURRENCY.values())


def currency_for(country_code: str | None) -> str | None:
    if not country_code:
        return None
    return COUNTRY_CURRENCY.get(country_code.upper())
