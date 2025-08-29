## PXE / iPXE Telemetry Boot

This directory contains:
- `ipxe/menu.ipxe`: an iPXE script with a Telemetry menu entry
- `overlay/`: Alpine Linux overlay (apkovl) that auto-runs telemetry collection
- `build_apkovl.ps1`: builds `telemetry.apkovl.tar.gz`

### Build the overlay (Windows PowerShell)
```powershell
pwsh pxe/build_apkovl.ps1
```
This generates `pxe/telemetry.apkovl.tar.gz`.

### Host files over HTTP
Place the following under your HTTP root (e.g., `C:\pxe\http`) and adjust URLs in `ipxe/menu.ipxe`:
- Alpine kernel+initramfs (`vmlinuz-lts`, `initramfs-lts`) from Alpine mirror
- `pxe/telemetry.apkovl.tar.gz` at `apkovl/telemetry.apkovl.tar.gz`

### iPXE chainloading
- For BIOS/UEFI DHCP, set option 67 (bootfile) to your iPXE binary (`undionly.kpxe` for BIOS or `ipxe.efi` for UEFI).
- Configure iPXE to chain to `http://<your-server>/ipxe/menu.ipxe`.

Example iPXE DHCP snippet (dnsmasq):
```
# Serve iPXE binary depending on arch
pxe-service=x86PC, "iPXE", undionly.kpxe
pxe-service=BC_EFI, "iPXE UEFI", ipxe.efi
# Chain to menu
dhcp-match=set:ipxe,175 # iPXE sends option 175
dhcp-boot=tag:ipxe,http://pxe.example.local/ipxe/menu.ipxe
```

### Telemetry upload URL
The iPXE menu passes `srg_url` via kernel params. Ensure your backend accepts `text/plain` POST at `/telemetry/upload`.

### What is collected
- `serial` from DMI if available
- `lshw` summary (base64)
- `ipmitool mc info` (base64)

Tweak `overlay/etc/local.d/10-telemetry.start` to add/remove tools.
