# JARVIS VM Remote Access

## Recommended topology

- VirtualBox Ubuntu VM remains the persistent server.
- Tailscale provides private device-to-device reachability.
- SSH is the default administration channel.
- Optional XFCE + xrdp provides a graphical Remote Desktop session.
- xrdp and SSH must be reachable only through the private VPN or a trusted private LAN.

## Network restrictions

Do not configure public router port forwarding for TCP 3389 (RDP) or TCP 22 (SSH). Do not bind an unauthenticated JARVIS API to a public interface. Use Tailscale ACL/device approval and host firewall rules.

## Startup dependencies

The JARVIS systemd service should start after network-online and tailscaled, restart on failure, run as an unprivileged dedicated service account, and read secrets from a permission-restricted environment file. The Windows client should use a Windows startup task and retry the VM health endpoint rather than assuming the VM is ready immediately.

## Important limitation

Remote Desktop is not the JARVIS command channel. The authenticated JARVIS API and client heartbeat must continue working when the RDP window is closed. If the VM is headless, RDP requires a desktop environment and xrdp; installing these changes resource usage and must be tested against the VM's allocated RAM and CPU before enabling them.
