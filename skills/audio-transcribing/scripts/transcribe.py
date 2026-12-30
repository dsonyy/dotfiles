#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["av<16", "onnx-asr[cpu,hub]>=0.13.0"]
# ///
import sys

import av
import numpy as np
import onnx_asr

RATE = 16000


def read(path):
    resampler = av.AudioResampler("flt", "mono", RATE)
    with av.open(path) as file:
        frames = [out for frame in file.decode(audio=0) for out in resampler.resample(frame)]
    return np.concatenate([frame.to_ndarray()[0] for frame in frames + resampler.resample(None)])


def pieces(audio):
    # the model takes a limited length, so cut at the quietest moment between 20 and 30 s
    while len(audio) > 30 * RATE:
        window = audio[20 * RATE : 30 * RATE] ** 2
        cut = 20 * RATE + RATE // 10 * int(window.reshape(-1, RATE // 10).sum(1).argmin()) + RATE // 20
        yield audio[:cut]
        audio = audio[cut:]
    yield audio


model = onnx_asr.load_model("nemo-parakeet-tdt-0.6b-v3", quantization="int8")
print("\n".join(filter(None, (model.recognize(piece, sample_rate=RATE) for piece in pieces(read(sys.argv[1]))))))
