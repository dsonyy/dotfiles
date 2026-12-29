#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["av<16", "faster-whisper>=1.2.1"]
# ///
import sys

from faster_whisper import WhisperModel
from huggingface_hub.errors import LocalEntryNotFoundError

args = {"device": "cpu", "compute_type": "int8"}
try:
    # the online check for a newer model can hang for minutes
    model = WhisperModel("large-v3-turbo", local_files_only=True, **args)
except LocalEntryNotFoundError:
    model = WhisperModel("large-v3-turbo", **args)
segments, _ = model.transcribe(sys.argv[1], vad_filter=True)
print("\n".join(segment.text.strip() for segment in segments))
