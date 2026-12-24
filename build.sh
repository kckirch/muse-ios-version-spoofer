#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p dist
xcrun --sdk iphoneos clang -arch arm64 -miphoneos-version-min=18.0 -fobjc-arc \
  -dynamiclib -framework Foundation -framework UIKit \
  -install_name @rpath/MuseOSVersion.dylib src/StandaloneHook.m -o dist/MuseOSVersion.dylib
