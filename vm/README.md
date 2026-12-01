# JARVIS V9 VM Companion — Foundation

Status: architecture and compatibility baseline; not an installable release yet.

## Target environment

The existing project design uses a Windows host with an Ubuntu Server VM in VirtualBox, private Tailscale networking, and SSH administration. The Windows desktop client owns microphone, speaker, and Windows application access. The Ubuntu VM is the persistent coordination and storage server.

## Responsibilities

- VM: authenticated API, persistent SQLite data, task queue, update metadata, health checks, and central logs.
- Windows client: microphone capture, speech playback, native Windows UI, and Windows-only application/file operations.
- Natural-language layer: converts ordinary speech/text into typed action requests. It must never execute model-generated shell text directly.
- Executor: validates each typed action, applies an allowlist and path/permission policy, requests confirmation for consequential actions, executes without shell interpolation, and reports verified results.

## Persistence rule

Runtime user data must remain on the VM and must never be overwritten by application updates. Store memory, conversation records, preferences, task history, voice settings, and logs under a dedicated data directory outside the application/release directory. Back up the data directory before migrations. GitHub must contain code and non-secret defaults only, never personal memory, recordings, API keys, tokens, or private logs.

## Boot model

1. Windows host starts the VirtualBox VM using a host startup task.
2. Ubuntu starts the JARVIS service through systemd.
3. Tailscale establishes private connectivity.
4. Windows JARVIS client starts and retries authenticated health checks with bounded backoff.
5. Client reports online only after the VM health endpoint succeeds.
6. If the VM is unavailable, the client remains usable for local offline-safe functions and visibly reports disconnected status.

## Remote desktop

For a graphical Ubuntu Server desktop, use a lightweight desktop such as XFCE with xrdp, reachable only over the private Tailscale network. Do not expose RDP (3389) or SSH (22) to the public internet. SSH remains the preferred low-overhead administration path; Remote Desktop is optional and consumes additional VM RAM/CPU.

## Release gate

This directory is documentation only. Do not add it to an updater manifest or install it as a service until the VM OS/version, network interface, data paths, API authentication, migration/backup procedure, and integration tests are verified.
