#!/usr/bin/env bash
# Build Pixsoft's signed release APK inside a throwaway Docker container.
#
# Nothing is installed on your computer: Java 17 and the Android SDK live in the
# container, and the SDK and Gradle downloads are cached in ~/.cache/pixsoft-build
# so later builds are quick. Your key folder is mounted read-only and never copied.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: android/build-release.sh [KEY_FOLDER]

KEY_FOLDER holds keystore.properties and the keystore it names, for example:
  storeFile=pixsoft-release.jks      (a file name in KEY_FOLDER, not a path)
  storePassword=...
  keyAlias=pixsoft
  keyPassword=...
Default: $PIXSOFT_KEYS if set, otherwise the android/ folder of this repository.

Needs Docker (or Podman: PIXSOFT_DOCKER=podman). The signed APK is written to
android/app/build/outputs/apk/release/.
USAGE
}

fail() { echo "error: $*" >&2; exit 1; }

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then usage; exit 0; fi

ANDROID_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(dirname "$ANDROID_DIR")"
KEYS="${1:-${PIXSOFT_KEYS:-$ANDROID_DIR}}"
PROPS="$KEYS/keystore.properties"
IMAGE="eclipse-temurin:17-jdk"
CLT_URL="https://dl.google.com/android/repository/commandlinetools-linux-13114758_latest.zip"

# 1. Check the key folder before touching Docker.
[[ -f "$PROPS" ]] || fail "no keystore.properties in $KEYS (pass the folder that holds your key)"
STORE_FILE="$(sed -n 's/^storeFile[[:space:]]*=[[:space:]]*//p' "$PROPS" | tail -n 1 | tr -d '\r')"
[[ -n "$STORE_FILE" ]] || fail "$PROPS has no storeFile= line"
[[ "$STORE_FILE" != */* ]] || fail "storeFile must be a file name in $KEYS, not a path (got $STORE_FILE)"
[[ -f "$KEYS/$STORE_FILE" ]] || fail "keystore $KEYS/$STORE_FILE not found"
KEYS="$(cd "$KEYS" && pwd)"

# 2. Docker (or Podman) must be installed and running.
DOCKER="${PIXSOFT_DOCKER:-docker}"
command -v "$DOCKER" >/dev/null 2>&1 || fail "Docker not found (install it, or set PIXSOFT_DOCKER=podman)"
"$DOCKER" info >/dev/null 2>&1 || fail "Docker is not running, or you lack permission to use it"

CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/pixsoft-build"
mkdir -p "$CACHE/sdk" "$CACHE/gradle"

echo "Building the signed release APK in $IMAGE (first run downloads the SDK, ~5 min)..."
"$DOCKER" run --rm --user "$(id -u):$(id -g)" \
  -e HOME=/tmp/home -e ANDROID_HOME=/sdk -e GRADLE_USER_HOME=/gradle \
  -e PIXSOFT_KEYSTORE=/keys/keystore.properties -e CLT_URL="$CLT_URL" \
  -v "$REPO:/src" -v "$KEYS:/keys:ro" -v "$CACHE/sdk:/sdk" -v "$CACHE/gradle:/gradle" \
  -w /src/android "$IMAGE" bash -c '
    set -euo pipefail
    mkdir -p /tmp/home
    if [[ ! -x /sdk/cmdline-tools/latest/bin/sdkmanager ]]; then
      cd /tmp && curl -sSfL -o clt.zip "$CLT_URL" && jar xf clt.zip
      mkdir -p /sdk/cmdline-tools && rm -rf /sdk/cmdline-tools/latest
      mv cmdline-tools /sdk/cmdline-tools/latest && chmod +x /sdk/cmdline-tools/latest/bin/*
    fi
    yes | /sdk/cmdline-tools/latest/bin/sdkmanager --licenses >/dev/null || true
    /sdk/cmdline-tools/latest/bin/sdkmanager "platforms;android-36" "build-tools;36.0.0" >/dev/null
    cd /src/android
    ./gradlew --no-daemon -q :app:assembleRelease
    for apk in app/build/outputs/apk/release/*.apk; do
      echo "Signed APK: android/$apk"
      /sdk/build-tools/36.0.0/apksigner verify --print-certs "$apk" | grep -E "DN|SHA-256"
    done
  '
