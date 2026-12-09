// user.js — Firefox preferences managed by dotfiles.
//
// Read at every startup, applied on top of prefs.js, and never written to by
// Firefox. Values here always win, so changing them in about:config reverts at
// the next launch. Removing a line does NOT reset it: the old value stays in
// prefs.js. To fully forget something, delete prefs.js (it is regenerated).
//
// Symlinked into the active profile by `firefox-sync`.

// --- Interface / chrome -----------------------------------------------------
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);
user_pref("extensions.activeThemeID", "default-theme@mozilla.org");
user_pref("browser.toolbars.bookmarks.visibility", "never");
user_pref("sidebar.visibility", "hide-on-close");
user_pref("sidebar.main.tools", "opentabs,bookmarks,aichat,history,syncedtabs,passwords");
user_pref("accessibility.typeaheadfind.flashBar", 0);
user_pref("media.videocontrols.picture-in-picture.video-toggle.enabled", false);

// Toolbar layout. Version-sensitive: if it looks wrong after an update, reset
// it via Customize Toolbar and copy the new value here.
user_pref("browser.uiCustomization.state", "{\"placements\":{\"widget-overflow-fixed-list\":[],\"unified-extensions-area\":[],\"nav-bar\":[\"back-button\",\"forward-button\",\"stop-reload-button\",\"customizableui-special-spring1\",\"vertical-spacer\",\"urlbar-container\",\"customizableui-special-spring2\",\"downloads-button\",\"reset-pbm-toolbar-button\",\"unified-extensions-button\",\"ublock0_raymondhill_net-browser-action\"],\"toolbar-menubar\":[\"menubar-items\"],\"TabsToolbar\":[\"tabbrowser-tabs\",\"new-tab-button\",\"customizableui-special-spring3\",\"smartwindow-group-tabs-button\",\"ai-window-toggle\"],\"vertical-tabs\":[],\"PersonalToolbar\":[\"import-button\",\"personal-bookmarks\"]},\"seen\":[\"reset-pbm-toolbar-button\",\"smartwindow-group-tabs-button\",\"ai-window-toggle\",\"developer-button\",\"screenshot-button\",\"ipprotection-button\",\"ublock0_raymondhill_net-browser-action\"],\"dirtyAreaCache\":[\"nav-bar\",\"TabsToolbar\",\"vertical-tabs\",\"PersonalToolbar\",\"toolbar-menubar\"],\"currentVersion\":28,\"newElementCount\":3}");

// --- Privacy ----------------------------------------------------------------
// Always start in a private window, with no "are you sure" prompt.
user_pref("browser.privatebrowsing.autostart", true);
user_pref("browser.privatebrowsing.resetPBM.showConfirmationDialog", false);
user_pref("browser.contentblocking.category", "standard");
user_pref("privacy.clearHistory.formdata", true);
user_pref("privacy.clearHistory.siteSettings", true);
user_pref("privacy.clearOnShutdown_v2.formdata", true);

// Telemetry / data reporting off.
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("datareporting.usage.uploadEnabled", false);

// --- Network ----------------------------------------------------------------
user_pref("network.dns.disablePrefetch", true);
user_pref("network.prefetch-next", false);
user_pref("network.http.speculative-parallel-limit", 0);

// --- New tab ----------------------------------------------------------------
user_pref("browser.newtabpage.activity-stream.feeds.topsites", false);
user_pref("browser.newtabpage.activity-stream.widgets.enabled", false);
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.addons", false);
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.features", false);
user_pref("browser.newtabpage.activity-stream.newtabWallpapers.user.enabled", true);
user_pref("browser.newtabpage.activity-stream.newtabWallpapers.wallpaper", "dark-mountain");

// --- Address bar ------------------------------------------------------------
user_pref("browser.urlbar.suggest.engines", false);
user_pref("browser.urlbar.suggest.quickactions", false);
user_pref("browser.urlbar.suggest.topsites", false);

// --- Downloads --------------------------------------------------------------
// Adjust the path if the username differs on another machine.
user_pref("browser.download.dir", "/home/felipe/downloads");
user_pref("browser.download.folderList", 2);

// --- Translations -----------------------------------------------------------
user_pref("browser.translations.automaticallyPopup", false);
user_pref("browser.translations.neverTranslateLanguages", "es");

// --- Add-ons ----------------------------------------------------------------
// Allow extensions copied/linked into <profile>/extensions/ by firefox-sync to
// be enabled automatically on first run. Without this, Firefox detects them but
// leaves them disabled as "sideloaded". Only affects the profile scope; add-ons
// you install from AMO are unaffected.
user_pref("extensions.autoDisableScopes", 0);
