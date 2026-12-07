# ShipShow für Home Assistant

[English](README.md) · **Deutsch**

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)

![ShipShow für Home Assistant](docs/images/banner.svg)

Benutzerdefinierte Home-Assistant-Integration für die dokumentierte externe ShipShow-API. Jede Sendung aus der ShipShow-App wird ein eigenes Gerät mit Status, Ankunftszeit, verbleibenden Stopps und Kalendereintrag.

![So funktioniert's: ShipShow-App → API → Home Assistant → Push](docs/images/how-it-works.svg)

Version `1.4.1` ist mit Home Assistant `2026.8` kompatibel und gegen `2026.8.1`
getestet. Bestehende Entity-IDs werden bei der erforderlichen Geräte- und
Unique-ID-Migration beibehalten.

## Video

[![Video: ShipShow in Home Assistant (YouTube)](docs/images/video.jpg)](https://youtu.be/1HiZEEAN8kA)

▶ **[Video auf YouTube ansehen](https://youtu.be/1HiZEEAN8kA)** (3 Min.): Jedes Paket ein eigenes Gerät, Liefertermine im Kalender, Push bei „In Zustellung“ und bei Amazon die verbleibenden Stopps. · [Short (38 s)](https://youtube.com/shorts/uCgbjxGXAbo)

## Funktionen

- Einrichtung über den Home-Assistant-Konfigurationsdialog
- Nutzt den öffentlichen Endpunkt `GET /external/getTrackings`
- Unterstützt alle dokumentierten Abfrageoptionen: Kategorie, Suche, Statusfilter, Limit, Offset über Pagination, Sortierfeld und Sortierreihenfolge
- Automatische Pagination bis zur konfigurierten Seitengrenze
- Globale ShipShow-Entitäten an einem eigenen `ShipShow`-Gerät
- Automationsfreundliche Sensoren `ShipShow Aktuelle Lieferungen` und `ShipShow Lieferübersicht`
- Pro Sendung: Status, letzte Meldung, geplante Lieferung und Tage bis Lieferung
- Pro Sendung: Binärsensoren für Zugestellt, In Zustellung und Problem
- Pro Sendung: Kalender-Entitäten für geplante Liefertermine
- Dashboard-Attribute für Auto Entities: `shipshow_scope`, `shipshow_dashboard_group`, `shipshow_entity_group`, `shipshow_entity_role`
- Diagnose mit ausgeblendetem API-Schlüssel
- HACS-Metadaten und GitHub-Validierungsworkflows

<img src="docs/images/parcel.svg" alt="Beispiel-Sendung mit Status, letzter Meldung, geplanter Lieferung und Stopps" width="460">

*Illustration – Beispieldaten einer Sendung.*

![Sendungsgerät in Home Assistant](docs/images/ha-device-page.png)

*Echter Screenshot aus einer Home-Assistant-Installation (persönliche Daten ersetzt).*

## Voraussetzungen

- ShipShow-Pro-Abo
- API-Schlüssel aus der ShipShow-App unter Einstellungen > API-Schlüssel

## Installation mit HACS

1. Dieses Repository in HACS als benutzerdefiniertes Repository hinzufügen.
2. Kategorie `Integration` auswählen.
3. `ShipShow` installieren.
4. Home Assistant neu starten.
5. Einstellungen > Geräte & Dienste > Integration hinzufügen > ShipShow öffnen.

## Optionen

Das Abrufintervall stellst du in Home Assistant hier ein:

Einstellungen > Geräte & Dienste > ShipShow > Konfigurieren > Abrufintervall

Der Wert wird in Sekunden angegeben. Der Mindestwert ist 60 Sekunden, passend zur Empfehlung der öffentlichen ShipShow-API. Nach dem Speichern lädt Home Assistant die Integration neu und der globale Sensor `ShipShow Abrufintervall` zeigt den aktiven Wert an.

### Zugestellte Pakete automatisch entfernen

Einstellungen > Geräte & Dienste > ShipShow > Konfigurieren > Zugestellte Pakete behalten (Tage)

- `0` (Standard): aus. Es gilt die Option „Zugestellte Pakete einschließen“; Geräte zugestellter Pakete bleiben als „nicht verfügbar“ in Home Assistant stehen.
- `1` oder mehr: Zugestellte Pakete bleiben so viele Tage nach der Zustellung sichtbar. Danach löscht die Integration das Paket-Gerät samt Sensoren automatisch. Pakete, die ohne Zustellmeldung aus ShipShow verschwinden, werden nach derselben Zeit entfernt. Das globale ShipShow-Gerät bleibt immer erhalten.

## Namensschema

Globale Entitäten hängen am Gerät `ShipShow` und heißen zum Beispiel:

- `sensor.shipshow_lieferuebersicht`
- `sensor.shipshow_aktuelle_lieferungen`
- `sensor.shipshow_pakete_gesamt`
- `sensor.shipshow_in_zustellung`
- `sensor.shipshow_abrufintervall`

Neue Sendungs-Entitäten bekommen vorgeschlagene Entity-IDs nach diesem Schema:

- `sensor.shipshow_lieferung_<sendungsnummer>_status`
- `sensor.shipshow_lieferung_<sendungsnummer>_uebersicht`
- `sensor.shipshow_lieferung_<sendungsnummer>_letzte_meldung`
- `sensor.shipshow_lieferung_<sendungsnummer>_geplante_lieferung`
- `sensor.shipshow_lieferung_<sendungsnummer>_tage_bis_lieferung`
- `binary_sensor.shipshow_lieferung_<sendungsnummer>_zugestellt`
- `binary_sensor.shipshow_lieferung_<sendungsnummer>_in_zustellung`
- `binary_sensor.shipshow_lieferung_<sendungsnummer>_problem`

Bestehende Entity-IDs benennt Home Assistant aus Sicherheitsgründen nicht automatisch um. Die neuen Attribute sind aber auch bei bestehenden Entitäten vorhanden.

In Home Assistant ist jede Sendung ein eigenes Gerät. Die Entitäten heißen innerhalb der Sendung nur noch `Status`, `Letzte Meldung`, `Geplante Lieferung` usw. Dadurch vermeidet die Oberfläche doppelte Namen wie `AirTag Joybuy ShipShow Lieferung AirTag Joybuy ...`.

## Auto Entities

Alle Sendungs-Entitäten tragen diese Attribute:

- `shipshow_scope: lieferung`
- `shipshow_dashboard_group: shipshow_lieferungen`
- `shipshow_entity_group: shipshow_lieferung_<sendungsnummer>`
- `shipshow_entity_role: uebersicht`, `status`, `letzte_meldung`, `geplante_lieferung`, `tage_bis_lieferung`, `zugestellt`, `in_zustellung` oder `problem`

Beispiel für eine Auto-Entities-Karte, die alle Sendungs-Entitäten automatisch einsammelt:

```yaml
type: custom:auto-entities
card:
  type: entities
  title: ShipShow Lieferungen
filter:
  include:
    - attributes:
        shipshow_dashboard_group: shipshow_lieferungen
sort:
  method: attribute
  attribute: shipshow_entity_group
```

Beispiel für eine klickbare Sendungsübersicht:

```yaml
type: custom:auto-entities
card:
  type: entities
  title: ShipShow Lieferungen
  show_header_toggle: false
filter:
  include:
    - attributes:
        shipshow_dashboard_group: shipshow_lieferungen
        shipshow_entity_role: uebersicht
      options:
        secondary_info: last-changed
        tap_action:
          action: more-info
  exclude:
    - state: unavailable
sort:
  method: name
```

Beim Klick auf eine Sendung öffnet Home Assistant das Detailfenster des `Übersicht`-Sensors. Dort stehen die Sendungsdetails als Attribute, unter anderem `meldung`, `sendungsnummer`, `sendungsverfolgung_url`, `verlauf`, `stopps`, `ankunft`, `ankunft_von`, `ankunft_bis`, `ankunft_geschaetzt` und `rohdaten`, wenn ShipShow diese Daten liefert.

Globale ShipShow-Entitäten lassen sich so sammeln:

```yaml
type: custom:auto-entities
card:
  type: entities
  title: ShipShow Übersicht
filter:
  include:
    - attributes:
        shipshow_dashboard_group: shipshow_global
sort:
  method: name
```

## Push-Automation für Zustellung und Stopps

Die Integration feuert Home-Assistant-Events, damit eine einzige Automation für alle aktuellen und zukünftigen Sendungen reicht.

Events:

- `shipshow_lieferung_in_zustellung`: Wird ausgelöst, wenn eine Sendung in Zustellung geht.
- `shipshow_stopps_weniger`: Wird ausgelöst, wenn die verbleibenden Stopps kleiner werden – und auch, wenn der Paketdienst zum ersten Mal Stopps meldet (`ereignis: stopps_bekannt`). Amazon schickt oft nur einen oder zwei Werte vor der Zustellung.

Event-Daten:

- `titel`
- `sendungsnummer`
- `dienstleister`
- `status`
- `meldung`
- `sendungsverfolgung_url`
- `stopps_verbleibend`
- `ankunft`: Ankunftszeit wie in der ShipShow-App (Schätzung `ca. 11:45`, Zeitfenster `11:15–13:30` oder einzelne Uhrzeit)
- `ankunft_von`, `ankunft_bis`, `ankunft_geschaetzt`
- `vorherige_stopps` beim Event `shipshow_stopps_weniger`
- `benachrichtigung`: fertiger deutscher Push-Text

In Home Assistant legst du eine Automation mit zwei Event-Triggern an:

1. Einstellungen > Automationen & Szenen > Automation erstellen.
2. Trigger `Event` auswählen.
3. Event-Typ `shipshow_lieferung_in_zustellung` hinzufügen.
4. Zweiten Event-Trigger mit `shipshow_stopps_weniger` hinzufügen.
5. Als Aktion deinen Mobile-App-Benachrichtigungsdienst auswählen.
6. Als Nachricht kannst du `trigger.event.data.benachrichtigung` verwenden.

Fertige Automation als YAML:

```yaml
alias: ShipShow – Paket kommt
triggers:
  - trigger: event
    event_type: shipshow_lieferung_in_zustellung
  - trigger: event
    event_type: shipshow_stopps_weniger
conditions:
  # optional: erst ab 5 verbleibenden Stopps melden
  - condition: template
    value_template: >
      {{ trigger.event.data.stopps_verbleibend is none
         or trigger.event.data.stopps_verbleibend <= 5 }}
actions:
  - action: notify.mobile_app_mein_handy
    data:
      title: "📦 {{ trigger.event.data.titel }}"
      message: "{{ trigger.event.data.benachrichtigung }}"
      data:
        url: "{{ trigger.event.data.sendungsverfolgung_url }}"
        tag: "shipshow-{{ trigger.event.data.sendungsnummer }}"
mode: queued
```

Die verbleibenden Stopps stammen aus dem API-Feld `deliverystopsremaining`. ShipShow liefert es für Amazon Logistics, solange das Paket in Zustellung ist (für andere Dienstleister und nach der Zustellung ist es `null`). Die Ankunftszeit entsteht aus `derivedeta` (Schätzung von ShipShow, nur Amazon), sonst aus `earliestdeliverytime` bis `scheduleddeliverytime` (Zeitfenster) oder aus `scheduleddeliverytime` allein. Fehlt das Feld `deliverystopsremaining` in der Antwort ganz (ältere API), durchsucht die Integration weiterhin Carrier-Metadaten, Lieferfortschrittsmeldungen und die neuesten Verlaufseinträge nach Stopps.

## API-Hinweise

Die öffentliche API-Dokumentation unter [shipshow.net/api](https://www.shipshow.net/api) dokumentiert:

- Basis-URL: `https://api.shipshow.net/external/`
- Endpunkt: `GET /external/getTrackings`
- Authentifizierung: Query-Parameter `apikey`
- Empfohlenes Abrufintervall: nicht öfter als einmal pro Minute
- Maximale Seitengröße: 50

Diese Integration folgt dem öffentlichen API-Vertrag und nutzt keine internen ShipShow-Web-App-Endpunkte.

Die API liefert die Sendungsverfolgungs-Links der Paketdienste auf Englisch. Die Integration schreibt sie auf die in Home Assistant eingestellte Sprache um (z. B. `dhl.de/de/...`, wenn Home Assistant auf Deutsch steht). Unterstützt: DHL (dhl.de, dhl.com), Österreichische Post sowie Links mit Sprachkennung wie `en_US` im Pfad oder im Parameter `loc`/`lang` (DPD, UPS und andere). Andere Links bleiben unverändert. Bietet ein Paketdienst die Sprache nicht an, bleibt es bei der englischen Seite.

## Fehlersuche

| Problem | Lösung |
|---|---|
| „Ungültiger API-Schlüssel“ | Schlüssel in der ShipShow-App unter *Einstellungen › API-Schlüssel* neu kopieren; Pro-Abo nötig. |
| Keine Stopps | ShipShow liefert Stopps nur für Amazon Logistics während der Zustellung. |
| Alte Pakete bleiben stehen | Option „Zugestellte Pakete behalten (Tage)“ auf 1 oder mehr stellen. |
| Fehler melden | *Einstellungen › Geräte & Dienste › ShipShow › Diagnose herunterladen* (API-Schlüssel ist ausgeblendet). |

## Lizenz

MIT – siehe [LICENSE](LICENSE). Kein offizielles ShipShow-Projekt.
