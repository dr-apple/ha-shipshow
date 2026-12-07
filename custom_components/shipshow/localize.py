"""Localize carrier tracking links to the Home Assistant language.

The ShipShow API returns the carrier tracking links in English (for example
``https://www.dhl.de/en/...``). These helpers rewrite the language part of
known link formats so the link opens in the language Home Assistant uses.
Links in unknown formats are returned unchanged.
"""

from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# Default region for a bare language code when building a locale like de_DE.
_DEFAULT_REGION = {
    "en": "US",
    "de": "DE",
    "fr": "FR",
    "it": "IT",
    "es": "ES",
    "nl": "NL",
    "pl": "PL",
    "pt": "PT",
    "cs": "CZ",
    "da": "DK",
    "sv": "SE",
    "nb": "NO",
    "fi": "FI",
    "hu": "HU",
    "sk": "SK",
    "sl": "SI",
    "hr": "HR",
    "ro": "RO",
    "bg": "BG",
    "el": "GR",
    "tr": "TR",
    "ja": "JP",
    "zh": "CN",
    "ko": "KR",
    "uk": "UA",
    "ru": "RU",
}

# dhl.com country sites: languages offered per country (English always exists).
_DHL_COM_LANGUAGES = {
    "de": {"de"},
    "at": {"de"},
    "ch": {"de", "fr", "it"},
    "fr": {"fr"},
    "be": {"fr", "nl"},
    "nl": {"nl"},
    "it": {"it"},
    "es": {"es"},
    "pl": {"pl"},
    "pt": {"pt"},
    "cz": {"cs"},
    "dk": {"da"},
    "se": {"sv"},
    "no": {"nb"},
    "fi": {"fi"},
}

_LOCALE_SEGMENT = re.compile(r"/([a-z]{2})_([A-Z]{2})(?=/|$)")
_LOCALE_PARAMS = {"loc", "locale", "lang", "language", "lng"}


def _split_language(language: str | None) -> tuple[str, str | None]:
    """Split a Home Assistant language like 'de' or 'en-GB' into (lang, region)."""
    parts = re.split(r"[-_]", (language or "en").strip())
    lang = parts[0].lower() or "en"
    region = parts[1].upper() if len(parts) > 1 and len(parts[1]) == 2 else None
    return lang, region


def _locale(lang: str, region: str | None, sep: str = "_") -> str:
    region = region or _DEFAULT_REGION.get(lang, lang.upper())
    return f"{lang}{sep}{region}"


def _dhl_de(path: str, lang: str) -> str:
    target = lang if lang in ("de", "en") else "en"
    return re.sub(r"^/(de|en)(?=/)", f"/{target}", path)


def _post_at(path: str, lang: str) -> str:
    if lang == "de":
        path = re.sub(r"^/en(?=/)", "", path)
        return path.replace("/item-details", "/sendungsdetails")
    if not path.startswith("/en/"):
        path = "/en" + path
    return path.replace("/sendungsdetails", "/item-details")


def _dhl_com(path: str, lang: str) -> str:
    match = re.match(r"^/([a-z]{2})-([a-z]{2})(?=/)", path)
    if not match:
        return path
    country = match.group(1)
    target = lang if lang in _DHL_COM_LANGUAGES.get(country, set()) else "en"
    return f"/{country}-{target}{path[match.end() :]}"


def localize_tracking_url(url: str | None, language: str | None) -> str | None:
    """Return the tracking link in the given Home Assistant language."""
    if not url or not isinstance(url, str):
        return url
    try:
        parts = urlsplit(url)
    except ValueError:
        return url
    host = (parts.hostname or "").lower()
    lang, region = _split_language(language)
    path = parts.path
    query = parts.query

    if host.endswith("dhl.de"):
        path = _dhl_de(path, lang)
    elif host.endswith("post.at"):
        path = _post_at(path, lang)
    elif host.endswith("dhl.com"):
        path = _dhl_com(path, lang)
    else:
        # Generic locale path segment like /en_US/ (DPD and others).
        path = _LOCALE_SEGMENT.sub(lambda _m: "/" + _locale(lang, region), path)

    if query:
        pairs = parse_qsl(query, keep_blank_values=True)
        changed = False
        new_pairs = []
        for key, value in pairs:
            if key.lower() in _LOCALE_PARAMS:
                if re.fullmatch(r"[a-zA-Z]{2}_[a-zA-Z]{2}", value):
                    value, changed = _locale(lang, region), True
                elif re.fullmatch(r"[a-zA-Z]{2}-[a-zA-Z]{2}", value):
                    value, changed = _locale(lang, region, "-"), True
                elif re.fullmatch(r"[a-zA-Z]{2}", value):
                    value, changed = lang, True
            new_pairs.append((key, value))
        if changed:
            query = urlencode(new_pairs)

    return urlunsplit((parts.scheme, parts.netloc, path, query, parts.fragment))
