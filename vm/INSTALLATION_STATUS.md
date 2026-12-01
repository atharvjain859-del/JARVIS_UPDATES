# JARVIS V9 VM implementation status

## Added to this development branch
- Authenticated Python-standard-library HTTP API.
- SQLite persistence for memory, conversation messages, and tasks.
- Health endpoint and task status updates.
- systemd unit with a dedicated unprivileged service account and filesystem restrictions.
- Ubuntu 24.04 installer that refuses to overwrite an existing service installation and requires active Tailscale.

## Not installed or tested on the user's VM
GitHub access does not provide a shell session into the user's VirtualBox guest or Windows host. No VM commands have been executed. The installer and service have not been run on the target VM. No existing JARVIS data has been migrated.

## Pre-install gates
1. Confirm VM RAM, vCPU, free disk, hostname and current IP.
2. Verify Tailscale status and SSH access.
3. Locate and back up existing ~/JARVIS_SERVER and its data.
4. Check whether TCP 8765 is already occupied.
5. Restrict API access to Tailscale; never expose it publicly.
6. Review installer and service files before running them.

## Remote desktop
XFCE and xrdp are not installed by this package. Check available RAM before adding a desktop to Ubuntu Server. Restrict RDP to Tailscale; do not port-forward TCP 3389 publicly. Windows host RDP hosting depends on edition; Windows Home cannot accept Microsoft's built-in Remote Desktop connections.

## Not yet implemented
- Windows client connector, secure token provisioning and reconnect logic.
- Automatic Windows host/VM startup orchestration.
- XFCE/xrdp installer.
- Natural-language planner and typed action schema.
- Windows CMD/PowerShell allowlisted executor.
- Offline speech recognition.
- Backup scheduler, migration and restore tests.
- Automated test suite and competition acceptance tests.

The installer creates a separate /var/lib/jarvis data store. It does not import, replace or delete existing data.
