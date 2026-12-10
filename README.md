# texzel-trl: Tamil transliteration

texzel-trl writes Malayalam, Telugu and Kannada letters as Tamil letters, one letter at a time. It is for people who run speech or OCR models on Tamil and sometimes get Tamil text back in a sister script.

It has no dependency. It loads no model. It does not touch the network.

## Why

Some speech models share sounds across the Dravidian scripts. You give them Tamil audio and they can write the right sounds in Malayalam, Telugu or Kannada letters. The text is correct by sound, but the script is wrong. If you read the audio again with the sister script banned, you lose letters and marks. If you map the letters, you keep everything.

## Install

Install from a release tag on GitHub:

```
pip install "texzel-trl @ git+https://github.com/Texzel/texzel-trl.git@v0.1.0"
```

The package works on Python 3.10 and later.

## First example

```python
from texzel_trl import leftover, to_tamil

tamil = to_tamil("തമിഴ്മണം കമഴും")
print(tamil)                   # தமிழ்மணம் கமழும்
print(repr(leftover(tamil)))   # '' (no letter was left in the sister script)
```

Letters from other scripts stay as they are:

```python
to_tamil("Hello, வணக்கம் සිංහල")   # 'Hello, வணக்கம் සිංහල'
```

## API

| Name | What it does |
|---|---|
| `to_tamil(text) -> str` | Returns `text` with Malayalam, Telugu and Kannada letters written as Tamil letters. Other characters do not change. |
| `leftover(text) -> str` | Returns the characters of `text` that are in Malayalam, Telugu or Kannada. Call it on the output of `to_tamil`. Then it lists the letters that `to_tamil` could not map. |
| `BASES` | A dict. It gives the first code point of the Malayalam, Telugu and Kannada blocks. |
| `__version__` | The package version. |

Use `leftover` as a check. If `leftover(to_tamil(text))` is not empty, the text has a letter that has no Tamil letter. A good way to handle this is to read the audio again.

## How the mapping works

* The four scripts are Brahmic. A letter sits at the same offset in each Unicode block. The table uses the offset as its key.
* Voiced and aspirated stops become the plain Tamil stops, as Tamil spelling does. For example, the Malayalam letter for "ga" becomes the Tamil letter for "ka".
* The grantha letters that Tamil has are kept. These are the letters for "ja", "sha", "sa", "ha" and the Tamil "sha" variant.
* Malayalam chillu letters become a consonant with a pulli (the dot that removes the vowel).
* Malayalam "nta" is written in Tamil as "ndra" (the dental "n" stays dental).
* Digits become ASCII digits.
* A joiner after a virama is dropped.
* A letter with no Tamil letter stays as it was. `leftover` lists it.

## Configuration

There is none. The functions are pure. The same input always gives the same output.

## Versioning

texzel-trl follows semantic versioning. A version that starts with 0 may still break between minor versions.

* A change that maps a letter that was left over before is a minor change.
* A change to a mapping that already exists is a major change after 1.0.0. It changes the output for the same input.
* A removed or renamed name is a major change.

The changelog is in `CHANGELOG.md`.

## Development

```
uv run pytest -q
bash tools/ci.sh
```

`tools/ci.sh` runs the tests, the scrub check, the vendor check, and a build that it installs in a clean environment.

## Licence and credits

Apache License 2.0. See `LICENSE`, `NOTICE` and `CREDITS.md`. The table is original work. It uses no third party code or data.

Used by Texzel.

## Contributing

Open an issue or a pull request. A change to a mapping needs a test that shows the old and the new output. By contributing you agree that your work is under the Apache License 2.0.
