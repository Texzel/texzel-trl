# texzel-trl: Tamil transliteration correction

A small Python library that rewrites Malayalam, Telugu and Kannada letters as Tamil letters, for Tamil text that a speech-to-text model wrote in the wrong script (alphabet).

omniASR, Meta's multilingual speech model, sometimes writes "തമിഴ്" (Malayalam letters) where it should write "தமிழ்". Malayalam, Telugu and Kannada sound close to Tamil, so the model hears the Tamil words correctly and then spells them in the script of a related language. Only the letters need fixing. The first line of the example below is a real case (`MIX_C000` in `tests/test_texzel_trl.py`).

texzel-trl turns that text back into Tamil script letter by letter with fixed rules. It runs offline, needs no model, and uses only the standard library. Every mapping can be read in one table.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/script-dark.png">
    <img src="docs/img/script-light.png" alt="A Tamil sentence written in Malayalam letters, then the same sentence in Tamil script after to_tamil. Below, the letter ka in Malayalam, Telugu and Kannada, all mapping to the Tamil letter ka." width="90%">
  </picture>
</p>

## Highlights

* One function does the work: `to_tamil(text)`. CI runs on Python 3.10 to 3.14.
* The letters a Tamil reader needs are all mapped: the independent vowels, the consonants from ka to ha, the vowel signs, the virama (the sign that removes a consonant's vowel) and the digits. The tests check each one in each of the three scripts.
* Text with no Malayalam, Telugu or Kannada letter comes back unchanged (the same object). English, Tamil, Sinhala, Arabic, ASCII digits and punctuation are never touched.
* `leftover(text)` returns the letters that have no Tamil equivalent, so you can choose what to do with them. A test pins how many code points stay unmapped per script: 39 in Malayalam, 47 in Telugu, 46 in Kannada, of 128 each.
* The same input always gives the same output. The whole mapping is one table in one file of about 70 lines (`src/texzel_trl/__init__.py`).

## Quick start

Install from the GitHub release tag (the package is not on PyPI yet):

```
pip install "texzel-trl @ git+https://github.com/Texzel/texzel-trl.git@v0.1.0"
```

```python
from texzel_trl import leftover, to_tamil

text = to_tamil("അഷ്വെൻസ് തമിഴ്മണം കമഴും പലകാരം.")   # Tamil speech, written in Malayalam letters
print(text)
print(repr(leftover(text)))                        # '' means every letter was mapped

print(to_tamil("నేను ఇంటికి వెళ్తున్నాను"))              # Telugu letters
print(to_tamil("Hello, வணக்கம் ൧൨൩"))                # English and Tamil stay, Malayalam digits become 123

odd = to_tamil("കൎ")                                 # an archaic Malayalam sign with no Tamil letter
print(repr(odd), repr(leftover(odd)))
```

Output (Python 3.14, texzel-trl 0.1.0):

```
அஷ்வென்ஸ் தமிழ்மணம் கமழும் பலகாரம்.
''
நேநு இம்டிகி வெள்துந்நாநு
Hello, வணக்கம் 123
'கൎ' 'ൎ'
```

## How it works

Tamil, Malayalam, Telugu and Kannada are Brahmic scripts. Each has its own Unicode block, and the blocks list the letters in the same order:

| Script | Block starts at | "ka" |
|---|---|---|
| Tamil | U+0B80 | U+0B95 |
| Telugu | U+0C00 | U+0C15 |
| Kannada | U+0C80 | U+0C95 |
| Malayalam | U+0D00 | U+0D15 |

So "ka" sits at offset 0x15 in every block, the vowel sign "i" at 0x3F, and so on. texzel-trl reads the offset of each Malayalam, Telugu or Kannada character and looks it up in a table of Tamil letters.

The same letter sits at the same place in each block:

```mermaid
flowchart LR
    M["Malayalam ക<br/>U+0D15"] -->|offset 0x15| K["ka"]
    T["Telugu క<br/>U+0C15"] -->|offset 0x15| K
    N["Kannada ಕ<br/>U+0C95"] -->|offset 0x15| K
    K --> TA["Tamil க<br/>U+0B95"]
```

What `to_tamil` does with a piece of text:

```mermaid
flowchart TD
    IN[Input text] --> Q{"Any Malayalam, Telugu<br/>or Kannada letter?"}
    Q -->|no| SAME[Return the same string, unchanged]
    Q -->|yes| SEQ["Join multi-character Malayalam spellings first:<br/>old chillu forms, two-part vowel signs, ന്റ"]
    SEQ --> J[Drop a joiner after a virama]
    J --> LOOP[For each character]
    LOOP --> S{In one of the three blocks?}
    S -->|no| KEEP[Keep it: English, Tamil, Sinhala, digits, punctuation]
    S -->|yes| OFF[Offset = code point minus the block start]
    OFF --> X{"In the script's own table?<br/>chillus, length marks"}
    X -->|yes| OUT1[Its Tamil letter]
    X -->|no| C{"In the shared table?<br/>vowels, consonants, signs, digits"}
    C -->|yes| OUT2[Its Tamil letter]
    C -->|no| LEFT["Keep it as it was<br/>(leftover lists it)"]
```

A few rules cover the places where Tamil has fewer letters than the other three:

* Tamil has no separate letters for voiced stops (g, d, b) or aspirated stops (kh, gh, said with a puff of air), so Malayalam ga, gha and kha all become Tamil க (ka), as in normal Tamil spelling. The same holds for the rows of ட, த and ப. In the row of ச, ca and cha become ச, while ja and jha become the grantha letter ஜ (next point).
* Tamil keeps a few extra letters for Sanskrit and loan words (ஜ ஷ ஸ ஹ ஶ), called grantha letters. Those sounds map to them, so ജോലി becomes ஜோலி.
* Malayalam's chillu letters are consonants with no vowel, written as one character at the end of a syllable. Each becomes the Tamil consonant with a pulli, the dot that is Tamil's virama (ൻ becomes ன்). The older spelling of a chillu (consonant, virama, then a zero width joiner) is read the same way.
* Malayalam ന്റ is written as n followed by റ (one of Malayalam's two r letters) and read "nta". It becomes ன்ற, the Tamil spelling of that sound.
* The anusvara (a sign for a nasal sound) becomes ம். The visarga (a sign for a breathy h sound) becomes ஃ. Vocalic r, the vowel sound in "Krishna", becomes ரு (കൃ becomes கிரு). Malayalam vowel signs written as two code points are joined first. Digits become 0 to 9.

A character with no Tamil equivalent is left as it is, and `leftover` lists it.

## API

| Name | Signature | Returns |
|---|---|---|
| `to_tamil` | `to_tamil(text: str) -> str` | `text` with every Malayalam, Telugu and Kannada letter written as Tamil. Every other character is unchanged. |
| `leftover` | `leftover(text: str) -> str` | The characters of `text` that are still in Malayalam, Telugu or Kannada, in order. `""` means nothing is left. Call it on the output of `to_tamil`. |
| `BASES` | `dict[str, int]` | The first code point of each source block: `{"MALAYALAM": 0x0D00, "TELUGU": 0x0C00, "KANNADA": 0x0C80}`. |
| `__version__` | `str` | The package version, `"0.1.0"`. |

There is nothing to configure.

## Failure behaviour and limits

* `to_tamil` and `leftover` take a `str`. Anything else (`None`, `bytes`, a number) raises `TypeError`.
* The output is a letter for letter rewrite, not Tamil spelling. For example:
  * Telugu "నేను" becomes "நேநு", where Tamil spelling would write the second n as ன (நேனு).
  * The anusvara always becomes ம், so Telugu "ఇంటికి" becomes "இம்டிகி", where Tamil would write ண் before ட.
  * Tamil has two n letters, ந (tongue on the teeth) and ன (tongue further back), where Malayalam writes one, ന. It becomes ந everywhere except in a chillu and in ന്റ.
* The rewrite cannot be undone. Voiced, aspirated and plain stops all become one Tamil letter, so the original text cannot be rebuilt from the output.
* It does not check that the text is really Tamil speech. Real Malayalam, Telugu or Kannada text is turned into Tamil letters too. Decide before you call it, for example from the user's language settings (texzel-sr calls it only when the user's languages include Tamil).
* Unmapped characters stay as they are: unassigned code points (10 in Malayalam, 27 in Telugu, 35 in Kannada), archaic letters, signs used only for Sanskrit or old texts, and fraction signs. Check `leftover` and fall back to something else (read the audio again, or keep the text) when it is not empty.
* Only Malayalam, Telugu and Kannada are read. Devanagari (the script of Hindi), Sinhala and romanized Tamil are left alone.

## Where it fits in Texzel

Texzel is a self-hosted voice recorder system: you wear a small recorder, and your own server turns the day's audio into searchable text, summaries and notes. It works in English, Tamil, Sinhala and mixed speech.

Inside the speech router texzel-sr, texzel-trl repairs the script:

```mermaid
flowchart LR
    subgraph Wear["On the body"]
        FW["Recorder firmware<br/>texzel-fw"]
    end
    subgraph Phone["Phone and desktop"]
        APP["Relay app<br/>texzel-app"]
        TRAY["Desktop tray<br/>texzel-tray"]
    end
    subgraph Server["Your server"]
        SRV["Texzel server<br/>recordings, search, Ask, voices, web UI, API"]
        EXT["Extensions<br/>built with texzel-ext"]
        RT["Extension sandbox<br/>texzel-rt"]
        VE["Voice prints<br/>texzel-ve"]
    end
    subgraph GPU["GPU box (can be the same machine)"]
        SR["Speech router<br/>texzel-sr"]
        TRL["Tamil correction<br/>texzel-trl"]
        MS["Model stack<br/>texzel-ms: llama-swap and the models"]
    end
    PROTO[["Device protocol<br/>texzel-proto"]]
    FW -->|Bluetooth, sealed audio| APP
    APP -->|HTTPS| SRV
    TRAY -->|HTTPS| SRV
    SRV --> RT --> EXT
    SRV --> VE
    SRV -->|HTTP| SR
    SR --> TRL
    SR -->|HTTP| MS
    PROTO -.-> FW
    PROTO -.-> APP
    PROTO -.-> SRV
    style TRL fill:#E5482B,color:#fff,stroke:#E5482B
```

The highlighted box is this repository. Dotted lines mean "shares the format": the firmware, the app and the server all speak the device protocol.

| Repository | What it is |
|---|---|
| texzel-trl (this one) | Tamil transliteration correction |
| [texzel-sr](https://github.com/Texzel/texzel-sr) | Speech router: one speech-to-text API in front of several models |
| [texzel-ms](https://github.com/Texzel/texzel-ms) | GPU model stack |
| [texzel-ext](https://github.com/Texzel/texzel-ext) | Extension kit (coming soon) |
| [texzel-proto](https://github.com/Texzel/texzel-proto) | Device protocol (coming soon) |
| [texzel-ve](https://github.com/Texzel/texzel-ve) | Voice prints (coming soon) |
| [texzel-rt](https://github.com/Texzel/texzel-rt) | Extension sandbox (coming soon) |

texzel-trl does not depend on any other part of Texzel. Any program that gets Tamil text from a model can use it alone.

## Development

```
uv run pytest -q
bash tools/ci.sh
```

Both need [uv](https://docs.astral.sh/uv/). `tools/ci.sh` runs the tests, the scrub check (no secrets or private paths in tracked files), the vendor check (copies of other repositories must match their source; this one has none), and a build of the wheel installed in a clean virtual environment. The build needs network access.

## Versioning, licence, credits, contributing

* Versioning follows semver. A `0.x` version may still break between minor versions. Mapping a letter that used to be left over is a minor change. Changing an existing mapping changes the output for the same input, so after 1.0.0 it is a major change. See `CHANGELOG.md`.
* Licence: Apache 2.0. See `LICENSE` and `NOTICE`. The name Texzel and the logo are not open licensed.
* Credits: the table is original work of this project. See `CREDITS.md`.
* Contributing: open an issue first for a mapping change, with an example of the text and what Tamil should show. Every change needs a test.
