# texzel-trl: Tamil transliteration

Speech-to-text models sometimes hear Tamil correctly but write it in the wrong alphabet. Malayalam, Telugu and Kannada sound close to Tamil, so a model can spell Tamil words with Malayalam letters (or Telugu, or Kannada) instead of Tamil ones.

texzel-trl fixes that. It takes the text and rewrites those letters as Tamil letters. The words stay the same; only the alphabet changes.

```python
from texzel_trl import to_tamil

to_tamil("തമിഴ്മണം")   # Malayalam letters in
# 'தமிழ்மணம்'          # Tamil letters out, same word
```

It is a small, plain Python function. It needs no model, no internet and no other packages.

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
