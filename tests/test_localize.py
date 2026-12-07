"""Tests for localizing carrier tracking links."""

from custom_components.shipshow.localize import localize_tracking_url

DHL = "https://www.dhl.de/en/privatkunden/pakete-empfangen/verfolgen.html?piececode=00340435063425824100"
POST_AT = "https://www.post.at/en/sv/item-details?snr=CU330044241DE"


def test_dhl_de_german() -> None:
    assert localize_tracking_url(DHL, "de") == DHL.replace("/en/", "/de/")


def test_dhl_de_english_and_unsupported() -> None:
    assert localize_tracking_url(DHL, "en") == DHL
    assert localize_tracking_url(DHL, "fr") == DHL


def test_post_at_german_and_back() -> None:
    german = localize_tracking_url(POST_AT, "de")
    assert german == "https://www.post.at/sv/sendungsdetails?snr=CU330044241DE"
    assert localize_tracking_url(german, "en-GB") == POST_AT


def test_dhl_com_country_language() -> None:
    url = "https://www.dhl.com/at-en/home/tracking.html?tracking-id=123"
    assert localize_tracking_url(url, "de") == url.replace("at-en", "at-de")
    assert localize_tracking_url(url, "fr") == url


def test_generic_locale_segment_and_params() -> None:
    assert (
        localize_tracking_url("https://tracking.dpd.de/status/en_US/parcel/0123", "de")
        == "https://tracking.dpd.de/status/de_DE/parcel/0123"
    )
    assert (
        localize_tracking_url("https://www.ups.com/track?loc=en_US&tracknum=1Z", "de-AT")
        == "https://www.ups.com/track?loc=de_AT&tracknum=1Z"
    )


def test_unknown_and_empty_unchanged() -> None:
    url = "https://www.myhermes.de/empfangen/sendungsverfolgung/sendungsinformation#H123"
    assert localize_tracking_url(url, "de") == url
    assert localize_tracking_url(None, "de") is None
    assert localize_tracking_url("", "de") == ""
