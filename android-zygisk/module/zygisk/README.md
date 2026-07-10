This directory receives built Zygisk shared libraries.

Expected final files:

- `arm64-v8a.so`
- `armeabi-v7a.so` if 32-bit support is needed

The current repository scaffolds native sources under `android-zygisk/native`,
but this machine does not have Android NDK or Magisk/Zygisk headers installed,
so the shared libraries are not built yet.
