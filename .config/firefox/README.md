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
└── policies.example.json      # optional, system-wide enforcement (needs root)
.local/bin/firefox-sync        # linker script
```

## Usage

```sh
firefox-sync                  # link into the default profile
firefox-sync "Some.Profile"   # link into a specific profile name or path
```

Update `user.js`, run `firefox-sync`, restart Firefox. Nothing else to copy.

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
  `xulstore.json` (window geometry), `times.json`, `extensions/`.

## Enforcing config / auto-installing extensions

`user.js` is per-profile and user-editable. For settings that must not be
changed, install `policies.example.json` as root:

```sh
sudo mkdir -p /etc/firefox/policies
sudo cp ~/.config/firefox/policies.example.json /etc/firefox/policies/policies.json
```

(Do not use `/usr/lib/firefox/distribution/` — package upgrades wipe it.)
