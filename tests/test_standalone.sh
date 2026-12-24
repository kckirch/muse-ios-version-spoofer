#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p dist/test
xcrun clang -fobjc-arc -dynamiclib -framework Foundation tests/fake_meta.m -o dist/test/HCHNetworkStack
xcrun clang -DMUSE_HOST_TEST -fobjc-arc -framework Foundation src/StandaloneHook.m tests/standalone_test.m -o dist/test/standalone_test
dist/test/standalone_test "$(pwd)/dist/test/HCHNetworkStack"
