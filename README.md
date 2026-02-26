# Labelle Web — Home Assistant Integration

A [HACS](https://hacs.xyz) custom integration for [Labelle Web](https://github.com/szrudi/labelle-web), the web-based label printing server for DYMO USB printers.

## What it does

- Connects Home Assistant to a Labelle Web server on your network
- Creates **sensor entities** for each connected printer (shows status)
- Creates **button entities** for quick test prints
- Exposes **services** (`labelle_web.print_label`, `labelle_web.preview`, `labelle_web.refresh_printers`) for use in automations, scripts, and the UI

## Prerequisites

- A running [Labelle Web](https://github.com/szrudi/labelle-web) instance (e.g., on a Raspberry Pi with a DYMO printer)
- The server must be accessible from your Home Assistant instance over the network

## Installation

1. Open HACS in Home Assistant
2. Go to **Integrations** → three-dot menu → **Custom repositories**
3. Add `https://github.com/szrudi/labelle-web-hacs` with category **Integration**
4. Search for "Labelle Web" and install
5. Restart Home Assistant

## Configuration

1. Go to **Settings** → **Devices & Services** → **Add Integration**
2. Search for "Labelle Web"
3. Enter the URL of your Labelle Web server (e.g., `http://192.168.1.50:5000`)
4. The integration validates the connection and creates entities for each detected printer

## Entities

### Sensors

One sensor per connected printer showing:
- **State**: `ok` when the server is reachable, `unavailable` otherwise
- **Attributes**: printer ID, vendor/product ID, serial number

### Buttons

One button per printer — press to print a short test label ("Hi").

## Services

### `labelle_web.print_label`

Print a label with custom content.

```yaml
service: labelle_web.print_label
data:
  widgets:
    - type: text
      content: "Hello World"
  settings:
    tape_size: 12
  printer_id: "printer_0"  # optional
```

### `labelle_web.preview`

Generate a PNG preview of a label without printing.

```yaml
service: labelle_web.preview
data:
  widgets:
    - type: text
      content: "Preview me"
```

### `labelle_web.refresh_printers`

Re-scan for connected printers and update entities.

```yaml
service: labelle_web.refresh_printers
```

## Example Automations

### Print a label when the doorbell rings

```yaml
automation:
  - alias: "Doorbell label"
    trigger:
      - platform: state
        entity_id: binary_sensor.doorbell
        to: "on"
    action:
      - service: labelle_web.print_label
        data:
          widgets:
            - type: text
              content: "Someone is at the door!"
```

### Print the shopping list on demand

```yaml
script:
  print_shopping_list:
    alias: "Print Shopping List"
    sequence:
      - service: labelle_web.print_label
        data:
          widgets:
            - type: text
              content: "{{ states('sensor.shopping_list') }}"
```

## License

See [LICENSE](LICENSE).
