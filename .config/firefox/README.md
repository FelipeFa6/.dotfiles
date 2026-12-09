# Firefox dotfiles

Source files for a reproducible Firefox setup. `firefox-sync` symlinks these
into the real profile (Firefox generates the profile dir name, so it cannot be
tracked directly).

```
.config/firefox/
├── user.js                    # preferences, re-applied at every startup
├── chrome/
│   ├── userChrome.css         # browser UI styling
│   └── userContent.css        # web page styling
├── extensions/                # signed XPIs, linked into the profile
│   ├── uBlock0@raymondhill.net.xpi
│   └── vim-vixen@i-beam.org.xpi
└── policies.example.json      # optional, system-wide enforcement (needs root)
.local/bin/firefox-sync        # linker script
```

## Usage

```sh
firefox-sync                  # link into the default profile
firefox-sync "Some.Profile"   # link into a specific profile name or path
```

Update `user.js`, run `firefox-sync`, restart Firefox. Nothing else to copy.

## Add-ons

Tracked in the profile, no root needed:

- Put signed `.xpi` files in `extensions/`, named `<addon-id>.xpi` (the ID is
  shown in `about:addons` or in the addons.mozilla.org URL).
- `firefox-sync` symlinks each XPI into `<profile>/extensions/`.
- `user.js` sets `extensions.autoDisableScopes` to `0`; without it Firefox
  detects sideloaded XPIs but leaves them disabled.
- To add/update one: download the XPI, drop it here, run `firefox-sync`,
  restart Firefox. Firefox still updates it from AMO on its own; the sync never
  replaces a newer profile copy with an older repo copy.
- Add-on settings/data live in `storage/` and are not tracked, and
  `extensions.webextensions.uuids` is per-install. Reconfigure those manually
  (or export the add-on's settings) on a new machine.
- For non-removable, auto-installed add-ons, use `policies.example.json`.

Do not track `extensions.json`, `addonStartup.json.lz4`, or the profile's
`extensions/` directory itself — Firefox rewrites them.

## Where things live

- Profile root: `~/.config/mozilla/firefox` (Firefox 140+ on Arch; older
  systems use `~/.mozilla/firefox`). Override with `FIREFOX_PROFILE_ROOT`.
- `prefs.js` is Firefox's own file. Never edit or track it — it is rewritten on
  exit and full of per-machine telemetry IDs. `user.js` is the override layer.

## Caveats

- A pref in `user.js` cannot be changed permanently from the UI; it reverts on
  restart. Delete the line and also reset it in `about:config` (or delete
  `prefs.js` while Firefox is closed) to unmanage it.
- `browser.uiCustomization.state` and `browser.download.dir` are the most
  machine/version-sensitive entries — check them after an upgrade.
- Not tracked on purpose: `places.sqlite` (bookmarks/history), `cookies.sqlite`,
  `logins.db`, `key4.db`/`cert9.db`, `storage/`, `sessionstore-backups/`,
  `xulstore.json` (window geometry), `times.json`, `extensions.json`,
  `addonStartup.json.lz4`.

## Enforcing config / auto-installing extensions

`user.js` is per-profile and user-editable. For settings that must not be
changed, install `policies.example.json` as root:

```sh
sudo mkdir -p /etc/firefox/policies
sudo cp ~/.config/firefox/policies.example.json /etc/firefox/policies/policies.json
```

(Do not use `/usr/lib/firefox/distribution/` — package upgrades wipe it.)
