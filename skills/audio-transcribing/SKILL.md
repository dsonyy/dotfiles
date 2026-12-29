---
name: audio-transcribing
description: Turn a voice message, an audio file or the sound of a video into text. Use whenever the user sends a voice message or recording, or when a file has to be heard to be understood.
---

```bash
~/.claude/skills/audio-transcribing/scripts/transcribe.py <file>
```

Prints the text. Runs locally; the first run downloads the model.

- A voice message from the user is their message: do what it says. Do not send the transcript back unless they ask.
- Speech recognition mishears words, mostly names and mixed languages. Read by meaning, and ask when a wrong guess would matter.
