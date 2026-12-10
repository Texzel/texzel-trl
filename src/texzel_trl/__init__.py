"""Malayalam, Telugu and Kannada letters to Tamil letters, one letter at a time (no model, no dependency, nothing to licence: the
table below is this repo's own).

omniasr shares phonetics across the Dravidian scripts, so Tamil speech can come out in a sister script. The text is phonetically
right, so mapping it is better than reading the audio again with the sister script banned (that lost letters and marks).

The three scripts and Tamil are Brahmic: a letter sits at the same offset in its Unicode block, and the tables below are keyed by
that offset. Voiced and aspirated stops collapse to Tamil's plain ones, as Tamil spelling does (ഗ becomes க); the grantha letters
Tamil has (ஜ ஷ ஸ ஹ ஶ) are kept. Chillu letters become a consonant with a pulli. Whatever has no Tamil letter stays as it was, and
`leftover` lists it so the caller can fall back to reading the audio again."""

__version__ = "0.1.0"
__all__ = ["BASES", "leftover", "to_tamil", "__version__"]

BASES = {"MALAYALAM": 0x0D00, "TELUGU": 0x0C00, "KANNADA": 0x0C80}
_ALL = 0x7F

VOWELS = {0x05: "அ", 0x06: "ஆ", 0x07: "இ", 0x08: "ஈ", 0x09: "உ", 0x0A: "ஊ", 0x0B: "ரு", 0x0C: "லு", 0x0E: "எ", 0x0F: "ஏ",
          0x10: "ஐ", 0x12: "ஒ", 0x13: "ஓ", 0x14: "ஔ"}
_CONSONANTS = "ககககஙசசஜஜஞடடடடணததததநனபபபபமயரறலளழவஶஷஸஹ"   # offsets 0x15 to 0x39
CONSONANTS = {0x15 + i: c for i, c in enumerate(_CONSONANTS)}
SIGNS = {0x3E: "ா", 0x3F: "ி", 0x40: "ீ", 0x41: "ு", 0x42: "ூ", 0x43: "ிரு", 0x44: "ிரு", 0x46: "ெ", 0x47: "ே", 0x48: "ை",
         0x4A: "ொ", 0x4B: "ோ", 0x4C: "ௌ", 0x4D: "்"}
MARKS = {0x01: "", 0x02: "ம்", 0x03: "ஃ", 0x3D: ""}
DIGITS = {0x66 + i: str(i) for i in range(10)}
COMMON = {**VOWELS, **CONSONANTS, **SIGNS, **MARKS, **DIGITS}
EXTRA = {
    # Malayalam: the chillu letters (atomic, 0D7A to 0D7F, and the older 0D54 to 0D56), the au length mark
    "MALAYALAM": {0x7A: "ண்", 0x7B: "ன்", 0x7C: "ர்", 0x7D: "ல்", 0x7E: "ள்", 0x7F: "க்", 0x54: "ம்", 0x55: "ய்", 0x56: "ழ்", 0x57: "ௌ"},
    # Telugu and Kannada: the length marks of ai and au; Kannada's old la
    "TELUGU": {0x55: "", 0x56: ""},
    "KANNADA": {0x55: "", 0x56: "", 0x5E: "ழ"},
}
ZWJ, ZWNJ, VIRAMA = "‍", "‌", "്"
# Malayalam spellings that need more than one letter: the old chillu (consonant, virama, joiner), the two part vowel signs, and ന്റ
# (written nta, read and spelt in Tamil as ன்ற)
ML_SEQUENCES = [("ണ" + VIRAMA + ZWJ, "ൺ"), ("ന" + VIRAMA + ZWJ, "ൻ"), ("ര" + VIRAMA + ZWJ, "ർ"), ("ല" + VIRAMA + ZWJ, "ൽ"),
                ("ള" + VIRAMA + ZWJ, "ൾ"), ("ക" + VIRAMA + ZWJ, "ൿ"),
                ("ൊ", "ൊ"), ("ോ", "ോ"), ("ൌ", "ൌ"),
                ("ന" + VIRAMA + "റ", "ൻറ")]


def _script(c):
    for name, base in BASES.items():
        if base <= ord(c) <= base + _ALL:
            return name
    return None


def to_tamil(text):
    """`text` with the letters of Malayalam, Telugu and Kannada written as Tamil letters. Other characters are untouched."""
    if not any(_script(c) for c in text):
        return text
    for old, new in ML_SEQUENCES:
        text = text.replace(old, new)
    text = text.replace(VIRAMA + ZWJ, VIRAMA).replace(VIRAMA + ZWNJ, VIRAMA)
    out = []
    for c in text:
        script = _script(c)
        if not script:
            out.append(c)
            continue
        off = ord(c) - BASES[script]
        mapped = EXTRA[script].get(off, COMMON.get(off))
        out.append(c if mapped is None else mapped)
    return "".join(out)


def leftover(text):
    """The characters of `text` that are still in Malayalam, Telugu or Kannada: what to_tamil could not map."""
    return "".join(c for c in text if _script(c))
