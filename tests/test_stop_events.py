"""Stop events: first reported stops and decreasing stops."""

from typing import Any
from unittest.mock import AsyncMock, patch

from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.shipshow.api import ShipShowClient, ShipShowPage
from custom_components.shipshow.const import CONF_API_BASE_URL, DOMAIN

EVENT = "shipshow_stopps_weniger"


def _tracking(stops: int | None) -> dict[str, Any]:
    return {
        "tracking_id": "t1",
        "trackingnumber": "n1",
        "title": "Paket",
        "last_status": "outfordelivery",
        "carrier": {"name": "Amazon"},
        "deliverystopsremaining": stops,
    }


async def _run(hass: HomeAssistant, values: list[int | None]) -> list:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ShipShow",
        data={CONF_API_KEY: "k", CONF_API_BASE_URL: "https://api.shipshow.net/external/"},
        options={},
    )
    entry.add_to_hass(hass)
    events = async_capture_events(hass, EVENT)
    fetch = AsyncMock(return_value=ShipShowPage(trackings=[_tracking(values[0])]))
    with patch.object(ShipShowClient, "async_get_all_trackings", new=fetch):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        for value in values[1:]:
            fetch.return_value = ShipShowPage(trackings=[_tracking(value)])
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
    return events


async def test_first_stops_fire_event(
    hass: HomeAssistant, enable_custom_integrations: None
) -> None:
    events = await _run(hass, [None, 9, None])
    assert len(events) == 1
    assert events[0].data["ereignis"] == "stopps_bekannt"
    assert events[0].data["stopps_verbleibend"] == 9
    assert "Noch 9 Stopps" in events[0].data["benachrichtigung"]


async def test_decreasing_stops_fire_event(
    hass: HomeAssistant, enable_custom_integrations: None
) -> None:
    events = await _run(hass, [None, 9, 7, 7, 3])
    assert [e.data["ereignis"] for e in events] == [
        "stopps_bekannt",
        "stopps_weniger",
        "stopps_weniger",
    ]
    assert events[-1].data["vorherige_stopps"] == 7


async def test_stops_at_startup_do_not_fire(
    hass: HomeAssistant, enable_custom_integrations: None
) -> None:
    events = await _run(hass, [9])
    assert events == []
