# PhoneBox integration

This optional add-on puts WiZ Ambient Sync status and Start / Stop controls in a PhoneBox Custom HTML widget. Keep PhoneBox's desktop agent on the same computer as WiZ Ambient Sync; the shortcuts call a loopback-only API on that computer.

## Set it up

1. Start WiZ Ambient Sync once. It creates a random PhoneBox command token in its user config at `%LOCALAPPDATA%\WiZAmbientSyncBeta\config.json` and listens only on `127.0.0.1:8767`.
2. Keep the PhoneBox desktop agent's local settings port at its default `8765`. WiZ Ambient Sync publishes one status value per second to that local PhoneBox agent. The value expires after five seconds if the WiZ app exits.
3. In PhoneBox Settings → Shortcuts, add three executable shortcuts. Point each at `powershell.exe`; set arguments as follows, replacing the path with the location of this folder:

   - ID `wiz-start`, label `Start WiZ sync`, arguments `-NoProfile -ExecutionPolicy Bypass -File "C:\path\to\phonebox\wiz-phonebox.ps1" start`
   - ID `wiz-stop`, label `Stop WiZ sync`, arguments `-NoProfile -ExecutionPolicy Bypass -File "C:\path\to\phonebox\wiz-phonebox.ps1" stop`
   - ID `wiz-action`, label `WiZ light or scene`, arguments `-NoProfile -ExecutionPolicy Bypass -File "C:\path\to\phonebox\wiz-phonebox.ps1" action {value}`. Turn on **Takes a number from a Custom HTML page or a script** and set minimum `1`, maximum `11`, step `1`.

4. In PhoneBox Settings → Pages, add a **Custom HTML** widget. Paste the contents of [`wiz-phonebox.html`](wiz-phonebox.html) into its HTML field and save.
5. Pair the phone with that PhoneBox computer and open the page. The card shows sync state, brightness, energy, impact, a toggle for each configured bulb/strip, and the eight scene presets from WiZ Ambient Sync. Start / Stop control the same engine as the desktop app. Light toggles remain available during sync; scene buttons are disabled during sync, matching the desktop app.

PhoneBox may generate different shortcut IDs from the labels. Use the exact IDs shown at the bottom of each shortcut's settings and update the `phonebox.run(...)` calls in the HTML to match. The widget uses the numeric action map below:

| Number | Action |
| ---: | --- |
| 1–3 | Toggle primary bulb, secondary bulb, WiZ strip (blank device slots are hidden) |
| 4–11 | Apply Cozy evening, Ocean, Party, Forest, Focus, Relax, Daylight, Night light to all configured lights |

## Local interfaces

- PhoneBox status: `POST http://127.0.0.1:8765/api/push/wiz-sync?ttl=5` (PhoneBox default local port; no key is needed for local requests).
- WiZ controls: authenticated `POST http://127.0.0.1:8767/api/start`, `/api/stop`, or `/api/action/<1–11>`, with `Authorization: Bearer <token>`.
- The WiZ bridge binds only to IPv4 loopback and accepts only the listed sync, light, and scene actions. The HTML never contains the token; the desktop shortcut script reads it from the WiZ user config.

If either app is installed on another computer, this local shortcut setup will not control it. PhoneBox Wi-Fi webhooks are intended for sending values into PhoneBox, not for exposing this WiZ command bridge to the network.
