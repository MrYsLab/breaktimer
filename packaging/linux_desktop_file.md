Linux (GNOME) Desktop Integration

To pin BreakTimer to the GNOME Dock with its own icon, create ~/.local/share/applications/breaktimer.desktop:

```text
[Desktop Entry]
Type=Application
Version=1.0
Name=BreakTimer
Comment=Cross-platform Tkinter break reminder timer
Exec=/home/afy/breaktimer/.venv/bin/python -m breaktimer
Path=/home/afy/breaktimer
Icon=breaktimer
Terminal=false
Categories=Utility;Clock;
StartupNotify=true
StartupWMClass=breaktimer
```

**Note:** On GNOME (especially under Wayland), launching BreakTimer from Show Apps may 
take up to ~20 seconds before the icon attaches to the dock. Once the window opens, right-click its icon in the dock and choose Pin to Dash (or Add to Favorites), and keep StartupNotify=false in ~/.local/share/applications/breaktimer.desktop to avoid lingering launch indicators.

Then validate and refresh your desktop database:

```bash
desktop-file-validate ~/.local/share/applications/breaktimer.desktop
update-desktop-database ~/.local/share/applications
```
