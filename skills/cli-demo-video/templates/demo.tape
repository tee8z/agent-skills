# CLI demo template. Copy it to a scratch directory, edit the setup and the
# typed command, then run: vhs validate demo.tape && vhs demo.tape
Output raw.mp4

Require bash

Set Shell bash
Set FontFamily "JetBrainsMono Nerd Font"
Set FontSize 19
Set LineHeight 1.0
Set Width 1080
Set Height 1350
Set Padding 36
Set Margin 48
Set MarginFill "#E9EBF3"
Set WindowBar Colorful
Set WindowBarSize 44
Set BorderRadius 14
Set TypingSpeed 38ms
Set CursorBlink false
Set Framerate 30
Set Theme { "name": "demo-night", "black": "#1b1c34", "red": "#ff6b81", "green": "#4ade80", "yellow": "#facc15", "blue": "#8b8cff", "magenta": "#c084fc", "cyan": "#67e8f9", "white": "#e5e7f0", "brightBlack": "#6b6f93", "brightRed": "#ff8fa0", "brightGreen": "#86efac", "brightYellow": "#fde68a", "brightBlue": "#a5a6ff", "brightMagenta": "#d8b4fe", "brightCyan": "#a5f3fc", "brightWhite": "#ffffff", "background": "#12132a", "foreground": "#e5e7f0", "selection": "#2b2d55", "cursor": "#8b8cff" }

# Hidden setup: never typed on camera. Load credentials here, not in Type lines.
Hide
Type "cd ~/src/my-cli"
Enter
Type `mycli() { ./target/debug/mycli "$@"; }`
Enter
Type "export PS1='\[\e[38;5;113m\]❯\[\e[0m\] ' PS2='  '"
Enter
Type "mycli --version >/dev/null 2>&1; clear"
Enter
Sleep 5s
Show

Sleep 800ms
Type "mycli jobs create \"
Enter
Type "  --target demo --priority high \"
Enter
Type "  --wait"
Sleep 700ms
Enter

# Interactive picker: filter, then choose.
Sleep 2s
Type@140ms "Rect"
Sleep 900ms
Enter

# Hold the payoff.
Sleep 8s

Hide
Type "rm -f output.json"
Enter
