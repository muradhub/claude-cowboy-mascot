# Claude Cowboy Mascot

An interactive mascot that stays at the bottom right of the Claude Code terminal, above the prompt. It appears while Claude is working or idle and plays one of 17 animations after 30–60 seconds at rest.

![Preview of 10 idle animations](animations/preview.gif)

[View all 17 animations](animations/all_animations.gif)

## Install

Run these commands in your terminal, then restart Claude Code.

```sh
claude plugin marketplace add muradhub/claude-cowboy-mascot
claude plugin install cowboy-spinner@claude-cowboy-mascot
```

In Claude Code, run `/tui fullscreen` if needed. The mascot requires a Claude Code build with terminal UI mod support and enough room above the prompt. Tested with Claude Code 2.1.358 on Windows. If you already have a local copy of `cowboy-spinner` in your Claude skills directory, disable that copy before enabling this one.

To try a local checkout for a single session, run `claude --plugin-dir ./cowboy-spinner` from the repository root.

## Disable or re-enable

To turn off the mascot while keeping it installed, run this in your terminal.

```sh
claude plugin disable cowboy-spinner@claude-cowboy-mascot
```

To turn the mascot back on, run the following command.

```sh
claude plugin enable cowboy-spinner@claude-cowboy-mascot
```

Restart Claude Code after either command.

## Interactions

- **Click the mascot** to make it purr, hop, and scatter stars and hearts.
- **Click and hold** to keep it purring for up to six seconds. Release to let it hop and scatter stars.
- **Pet it repeatedly** during a reaction to make the burst bigger.
- **Run `/pet`** for the same reaction from the keyboard.
- **With reduced motion enabled**, petting shows a smile and automatic animations are paused.

## Add animations and looks

- Edit the poses and timing in `animations/make_gifs.py`.
- From the repository root, regenerate the terminal frames with `python animations/export_frames.py cowboy-spinner/hooks/frames.ts`. The export uses only Python's standard library.
- To refresh the preview GIFs, install Pillow with `python -m pip install Pillow` and run `python animations/make_gifs.py`. Commit the updated `animations/preview.gif` and `animations/all_animations.gif`.
- Edit the petting poses and particle colors in `cowboy-spinner/hooks/pet.ts`.
- Run `claude plugin test ./cowboy-spinner` before sharing changes.

To uninstall, run `claude plugin uninstall cowboy-spinner@claude-cowboy-mascot` and restart Claude Code.
