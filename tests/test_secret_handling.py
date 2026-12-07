"""The API key must not show up in the unique ID or in diagnostics."""

import json
from unittest.mock import AsyncMock, patch

from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.shipshow.api import ShipShowClient, ShipShowPage, api_key_unique_id
from custom_components.shipshow.const import CONF_API_BASE_URL, DOMAIN
from custom_components.shipshow.diagnostics import async_get_config_entry_diagnostics

KEY = "31e50169-0000-4000-8000-secretsecret"


def _legacy_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="ShipShow",
        unique_id=KEY,
        version=1,
        minor_version=1,
        data={CONF_API_KEY: KEY, CONF_API_BASE_URL: "https://api.shipshow.net/external/"},
        options={},
    )


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    fetch = AsyncMock(return_value=ShipShowPage(trackings=[]))
    with patch.object(ShipShowClient, "async_get_all_trackings", new=fetch):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()


def test_unique_id_hash_is_stable_and_hides_key() -> None:
    assert api_key_unique_id(KEY) == api_key_unique_id(f"  {KEY} ")
    assert KEY not in api_key_unique_id(KEY)
    assert len(api_key_unique_id(KEY)) == 32


async def test_legacy_unique_id_is_migrated(
    hass: HomeAssistant, enable_custom_integrations: None
) -> None:
    entry = _legacy_entry()
    await _setup(hass, entry)
    assert entry.unique_id == api_key_unique_id(KEY)
    assert entry.minor_version == 2


async def test_diagnostics_hide_api_key(
    hass: HomeAssistant, enable_custom_integrations: None
) -> None:
    entry = _legacy_entry()
    await _setup(hass, entry)
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert KEY not in json.dumps(result, default=str)
    assert result["entry"]["data"][CONF_API_KEY] == "**REDACTED**"
