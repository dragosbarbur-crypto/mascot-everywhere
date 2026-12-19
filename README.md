# mascot-everywhere

A small pixel mascot for Claude Code. It sits above the prompt in every conversation, including ones already in progress, and reacts to you: it blinks, looks around, falls asleep when idle, "types" while Claude works, and cheers when a turn finishes. Click it for a random animation: wave, dance, jump, dizzy eyes or a happy bounce.

Use `/mascot` to open a side pane with the mascot and to bring it back after pressing "Ascunde" (hide). It is drawn by surfaces that show plugin UI, such as the terminal. Cloud sessions in the desktop app did not draw it in testing.

## Install

At the prompt of a terminal session:

`/plugin install mascot-everywhere --marketplace dragosbarbur-crypto/mascot-everywhere`

From a shell:

`claude plugin install mascot-everywhere --marketplace dragosbarbur-crypto/mascot-everywhere`

In the desktop app, where `/plugin` does not run: click + next to the prompt box, then Plugins, Add marketplace with `dragosbarbur-crypto/mascot-everywhere`, then Add plugin.

## License

MIT

## Agent: avatar-transformer

Ask Claude to use the `avatar-transformer` agent to turn your look into several fictional characters or avatars in photos, video files or a live camera feed (local MediaPipe + virtual camera recipe in the `avatar-transform` skill). It refuses to imitate real people without their consent and marks outputs as AI-modified.
