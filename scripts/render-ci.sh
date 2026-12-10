#!/bin/bash
# Real renders on a GitHub macOS runner (Xcode + iOS Simulator): build one app from its own Swift code, run it
# in the Simulator with -siteRenders, keep the widget pictures it draws and screenshots of its screens.
# Usage: render-ci.sh <slug>   (reads scripts/renders.conf; app source already checked out in ./app)
set -u
slug=$1; line=$(grep "^$slug|" scripts/renders.conf) || exit 1
IFS='|' read -r _ _ project scheme bundle args ipad <<<"$line"
out="$PWD/out/$slug"; mkdir -p "$out"; dd="$PWD/dd"
X=$(ls -d /Applications/Xcode_26*.app 2>/dev/null | sort -V | tail -1); [ -n "$X" ] && sudo xcode-select -s "$X"
xcodebuild -version | head -1
runtime=$(xcrun simctl list runtimes | grep -E '^iOS 26' | grep -v unavailable | tail -1 | grep -oE 'com\.apple\.CoreSimulator\.SimRuntime\.[A-Za-z0-9.-]+')
echo "runtime $runtime"
devtype() { xcrun simctl list devicetypes | grep -E "$1" | tail -1 | grep -oE 'com\.apple\.CoreSimulator\.SimDeviceType\.[A-Za-z0-9.-]+'; }
IPHONE=$(xcrun simctl create "Render iPhone" "$(devtype 'iPhone 17 Pro \(|iPhone 16 Pro \(')" "$runtime")
IPAD=$(xcrun simctl create "Render iPad" "$(devtype 'iPad Pro 13|iPad Pro \(12')" "$runtime")
boot() { xcrun simctl boot "$1"; xcrun simctl bootstatus "$1" -b >/dev/null
  xcrun simctl ui "$1" appearance dark
  xcrun simctl status_bar "$1" override --time 9:41 --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3; }
build() { xcodebuild build -project "app/$project" -scheme "$scheme" -configuration Debug -destination "id=$1" \
  -derivedDataPath "$dd" CODE_SIGNING_ALLOWED=NO -skipMacroValidation -skipPackagePluginValidation > "out/$slug-build.log" 2>&1 \
  || { grep -E "error:" "out/$slug-build.log" | head -40; return 1; }; }
shoot() { local u=$1 kind=$2 data
  local app; app=$(ls -d "$dd"/Build/Products/Debug-iphonesimulator/*.app | head -1)
  xcrun simctl install "$u" "$app" || return
  # shellcheck disable=SC2086
  xcrun simctl launch "$u" "$bundle" $args -siteRenders
  data=$(xcrun simctl get_app_container "$u" "$bundle" data)
  for i in $(seq 1 60); do [ -f "$data/Documents/SiteRenders/done" ] && break; sleep 2; done
  sleep 5
  xcrun simctl io "$u" screenshot --type=png "$out/screen-$kind.png"
  [ "$kind" = iphone ] && cp "$data"/Documents/SiteRenders/*.png "$data/Documents/SiteRenders/manifest.json" "$out/" 2>/dev/null
  xcrun simctl terminate "$u" "$bundle"; }
boot "$IPHONE"; build "$IPHONE" || exit 1; shoot "$IPHONE" iphone
if [ "$ipad" = yes ]; then boot "$IPAD"; build "$IPAD" && shoot "$IPAD" ipad; fi
for f in "$out"/screen-*.png; do sips -s format jpeg -s formatOptions 82 -Z 1600 "$f" --out "${f%.png}.jpg" >/dev/null && rm "$f"; done
for f in "$out"/*.png; do [ -f "$f" ] && sips -Z 900 "$f" >/dev/null; done
printf '{"app":"%s","commit":"%s","made":"%s"}\n' "$slug" "$(git -C app rev-parse HEAD)" "$(date -u +%FT%TZ)" > "$out/source.json"
ls -la "$out"
