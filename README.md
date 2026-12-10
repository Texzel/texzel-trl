# texzel-trl: Tamil transliteration

Speech-to-text models sometimes hear Tamil correctly but write it in the wrong alphabet. Malayalam, Telugu and Kannada sound close to Tamil, so a model can spell Tamil words with Malayalam letters (or Telugu, or Kannada) instead of Tamil ones.

texzel-trl fixes that. It takes the text and rewrites those letters as Tamil letters. The words stay the same; only the alphabet changes.

```python
from texzel_trl import to_tamil

to_tamil("തമിഴ്മണം")   # Malayalam letters in
# 'தமிழ்மணம்'          # Tamil letters out, same word
```

It is a small, plain Python function. It needs no model, no internet and no other packages.

## Where it fits in Texzel

Texzel is a self-hosted voice recorder system. You wear a small recorder, it records your day, and your own server turns the audio into searchable text, summaries and notes. Nothing goes to someone else's cloud unless you choose it. Texzel works in English, Tamil, Sinhala and mixed speech.

texzel-trl is one small piece of that system. It runs inside the speech step:

```
recorder ──▶ phone app ──▶ Texzel server ──▶ speech router ──▶ speech-to-text models
                                                  │
                                                  └─ texzel-trl: Tamil in the wrong alphabet
                                                     is rewritten in Tamil letters
```

1. The recorder sends audio through the phone app to your Texzel server.
2. The server sends the audio to the speech router (texzel-sr), which picks a speech-to-text model for each part of the recording by language.
3. When a part is Tamil but comes back in Malayalam, Telugu or Kannada letters, the router calls texzel-trl to fix the alphabet before the text goes back to the server.

Each piece of Texzel is published as its own repository, so you can use one without the rest. texzel-trl has no tie to Texzel at all: any program that gets Tamil text from a model can use it.

| Repository | What it is |
|---|---|
| texzel-trl (this one) | Tamil alphabet fix |
| [texzel-sr](https://github.com/Texzel/texzel-sr) | Speech router: one speech-to-text API in front of many models, chosen by language |
| more | The extension kit, the device protocol and the server stack follow, one at a time |

## Install

```
pip install "texzel-trl @ git+https://github.com/Texzel/texzel-trl.git@v0.1.0"
```

Python 3.10 or later.

## Use

```python
from texzel_trl import to_tamil, leftover

text = to_tamil(model_output)

if leftover(text):
    # A few letters have no Tamil match. They are still in the other alphabet.
    # Read the audio again, or keep the text as it is.
    ...
```

| Function | What it does |
|---|---|
| `to_tamil(text)` | Rewrites Malayalam, Telugu and Kannada letters as Tamil letters. Everything else (English, numbers, Tamil, Sinhala) is left alone. |
| `leftover(text)` | Returns any Malayalam, Telugu or Kannada letters still in the text. An empty result means the fix was complete. |

## Good to know

* Tamil has fewer letters than the other three alphabets. Where Tamil has no exact letter (for example "ga" or "dha"), the closest Tamil letter is used, the same way Tamil spelling normally does it.
* Digits in those alphabets become normal digits (0 to 9).
* The same input always gives the same output.

## Develop

```
uv run pytest -q
bash tools/ci.sh
```

## Licence

Apache 2.0. See `LICENSE`, `NOTICE` and `CREDITS.md`. Part of the Texzel project.
