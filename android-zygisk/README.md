# AndroidMcp Zygisk Module

This directory contains the Android-side privileged service for AndroidMcp.

The first milestone is a Magisk/Zygisk module that can:

- report module and root status;
- expose a local request interface for the desktop MCP server;
- read package, component, permission and process metadata for authorized research devices;
- provide a stable place to add deeper Zygisk-assisted collectors.

ADB remains the bootstrap and debugging channel. The Android-side service is the authority for root/Zygisk capabilities.
