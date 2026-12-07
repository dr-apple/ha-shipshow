# Changelog

## 1.4.2

- Maintenance: fix the lint and formatting errors that made the test workflow fail since 1.3.0. No functional changes.

## 1.4.1

- Docs: the README now links the walkthrough video on YouTube (German) and the Short. No code changes.

## 1.4.0

- The event `shipshow_stopps_weniger` now also fires when a parcel out for delivery reports stops for the first time (`ereignis: stopps_bekannt`, text "… ist in Zustellung. Noch 9 Stopps."). Amazon often reports only a single value before delivery, so until now no notification was sent at all. Nothing fires for stops that are already known when Home Assistant starts.

## 1.3.1

- Security: the downloaded diagnostics no longer contain the API key. The redaction did not reach the config entry data, so the key was shown in plain text.
- Security: the config entry no longer uses the API key as its unique ID. Existing entries are migrated to a hash of the key on the first start; entities, devices and options stay as they are.
- If you attached a diagnostics file to a public issue before, create a new API key in the ShipShow app.

## 1.3.0

- Carrier tracking links (`sendungsverfolgung_url`, device link) now open in the Home Assistant language instead of always in English: DHL (dhl.de, dhl.com), Österreichische Post, and links with a locale in the path or a `loc`/`lang` parameter (DPD, UPS and others). Unsupported languages fall back to English, unknown link formats stay unchanged.

## 1.2.0

- Add the option `Zugestellte Pakete behalten (Tage)` (`delivered_keep_days`, default `0` = off). With a value of 1 or more, delivered packages stay visible for that many days after they were first seen as delivered and are then removed automatically together with their device and sensors. The setting overrides `Zugestellte Pakete einschließen`.
- Packages that disappear from ShipShow without being reported as delivered are removed after the same number of days (not while the result list is cut off by the page limit).
- Packages that were never tracked before (old delivered history) are not added when the option is enabled.
- The global ShipShow device and its sensors are never removed.

## 1.1.0

- Read the remaining stops from the new API field `deliverystopsremaining` (Amazon Logistics, while out for delivery). When the field is present it is authoritative, so the text heuristics no longer produce false positives.
- Add the delivery time as shown in the ShipShow app: `ankunft` (ShipShow estimate from `derivedeta`, otherwise the window `earliestdeliverytime` to `scheduleddeliverytime`, otherwise the single time), plus `ankunft_von`, `ankunft_bis` and `ankunft_geschaetzt`, in the overview attributes, the compact delivery lists and the event data.
- Include the arrival time in the ready-to-send `benachrichtigung` text and in the delivery overview line.
- Note: since 2026-10-28 the ShipShow API honours query parameters on GET requests. Without `category_id` it returns the Inbox only (pass `all` for every folder).

## 1.0.0

- Fix the ShipShow options flow so the configuration menu opens reliably on newer Home Assistant versions.

## 0.9.0

- Add a per-delivery `Übersicht` sensor as the dashboard click target.
- Include compact shipment state plus full shipment attributes, including raw ShipShow payload, in the `Übersicht` sensor.
- Update Auto Entities examples to show delivery overview rows instead of status-only rows.

## 0.8.0

- Fix duplicated delivery names in dashboard rows by letting the delivery device provide the package name and the entity provide only the field name.
- Keep status sensor attributes as the detailed shipment popup target for dashboard `more-info` actions.

## 0.7.0

- Fire `shipshow_lieferung_in_zustellung` when a delivery enters out-for-delivery status.
- Fire `shipshow_stopps_weniger` when the remaining stop count decreases.
- Include delivery title, tracking number, carrier, tracking URL, message, remaining stops, and previous stops in event data where available.
- Include a ready-to-send German `benachrichtigung` text in delivery event data.
- Document the event-based push notification automation setup.

## 0.6.0

- Make the polling interval option clearer in Home Assistant with German descriptions and the 60-second minimum.
- Add a global `ShipShow Abrufintervall` sensor that shows the currently active polling interval in seconds.
- Document where to change the polling interval in Home Assistant.

## 0.5.0

- Add a global `ShipShow` device for account-level entities such as `ShipShow Lieferübersicht` and `ShipShow Aktuelle Lieferungen`.
- Introduce dashboard-friendly tracking names in the form `ShipShow Lieferung <Titel> - <Feld>`.
- Add Auto Entities attributes to every delivery entity: `shipshow_scope`, `shipshow_dashboard_group`, `shipshow_entity_group`, and `shipshow_entity_role`.
- Suggest stable entity ids for new deliveries, for example `sensor.shipshow_lieferung_<sendungsnummer>_status`.
- Document German naming and Auto Entities examples in the README.

## 0.4.0

- Show all active deliveries directly in the visible `Lieferübersicht` sensor state.
- Fix Home Assistant entity names that could still be prefixed with `UndefinedType._singleton`.
- Keep Amazon/carrier stop support active when ShipShow exposes stop metadata in the API response.

## 0.3.0

- Fix entity names that showed `UndefinedType._singleton`.
- Rename sensors and setup/options text to German.
- Add visible `Lieferübersicht` text sensor in addition to the numeric `Aktuelle Lieferungen` overview sensor.
- Translate status values and overview attributes to German.

## 0.2.0

- Add `Active Deliveries` overview sensor for automations.
- Include compact current delivery attributes with next delivery, out-for-delivery list, exception flag, and stop counts when ShipShow exposes carrier stop metadata.
- Extract stop counts from carrier metadata and English/German tracking messages.

## 0.1.0

- Initial ShipShow Home Assistant integration.
