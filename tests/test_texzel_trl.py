"""Script to script: Malayalam, Telugu and Kannada letters become Tamil letters.

The table tests come from the speech router of the Texzel box stack (services/router/tests/test_transliterate.py). The router keeps
the tests that run through its own job code. The coverage tests at the end are new."""

import pytest

import texzel_trl
from texzel_trl import BASES, leftover, to_tamil

MIX_C000 = "അഷ്വെൻസ് തമിഴ്മണം കമഴും പലകാരം."
MIX_C000_TAMIL = "அஷ்வென்ஸ் தமிழ்மணம் கமழும் பலகாரம்."
T = to_tamil


def test_mix_c000_becomes_exactly_the_tamil_text():
    assert T(MIX_C000) == MIX_C000_TAMIL


@pytest.mark.parametrize("ml,ta", [("ൺ", "ண்"), ("ൻ", "ன்"), ("ർ", "ர்"), ("ൽ", "ல்"), ("ൾ", "ள்"), ("ൿ", "க்"),
                                   ("ൔ", "ம்"), ("ൕ", "ய்"), ("ൖ", "ழ்")])
def test_every_chillu_letter_is_a_consonant_with_a_pulli(ml, ta):
    assert T(ml) == ta


def test_the_old_chillu_spelling_with_a_joiner_is_a_chillu_too():
    assert T("ന്‍") == "ன்" and T("ണ്‍") == "ண்" and T("ര്‍") == "ர்" and T("ല്‍") == "ல்" and T("ള്‍") == "ள்"


def test_anusvara_visarga_and_virama():
    assert T("കം") == "கம்" and T("അഃ") == "அஃ" and T("ക്") == "க்" and T("ക്ക") == "க்க"
    assert T("ക്‍") == "க்"        # a joiner after a virama is dropped


@pytest.mark.parametrize("ml,ta", [("കാ", "கா"), ("കി", "கி"), ("കീ", "கீ"), ("കു", "கு"), ("കൂ", "கூ"), ("കെ", "கெ"), ("കേ", "கே"),
                                   ("കൈ", "கை"), ("കൊ", "கொ"), ("കോ", "கோ"), ("കൌ", "கௌ"), ("കൗ", "கௌ"), ("കൃ", "கிரு")])
def test_every_vowel_sign(ml, ta):
    assert T(ml) == ta


def test_the_two_part_o_and_au_signs_become_the_single_tamil_sign():
    assert T("കൊ") == "கொ" and T("കോ") == "கோ" and T("കൌ") == "கௌ"


def test_independent_vowels():
    assert T("അആഇഈഉഊഎഏഐഒഓഔ") == "அஆஇஈஉஊஎஏஐஒஓஔ"


def test_voiced_and_aspirated_stops_collapse_and_the_grantha_letters_stay():
    assert T("കഖഗഘ") == "கககக" and T("ചഛ") == "சச" and T("ടഠഡഢ") == "டடடட" and T("തഥദധ") == "தததத" and T("പഫബഭ") == "பபபப"
    assert T("ജ") == "ஜ" and T("ഷ") == "ஷ" and T("സ") == "ஸ" and T("ഹ") == "ஹ" and T("ശ") == "ஶ"
    assert T("ഴ") == "ழ" and T("റ") == "ற" and T("ള") == "ள" and T("ണ") == "ண" and T("ഞ") == "ஞ" and T("ങ") == "ங"


def test_malayalam_nta_is_the_tamil_nra_and_the_dental_n_stays_dental():
    assert T("ഇന്റർ") == "இன்றர்" and T("നാം") == "நாம்"


def test_digits_and_other_letters_are_left_alone():
    assert T("൧൨൩ abc ரூ") == "123 abc ரூ"
    assert T("Hello, வணக்கம் සිංහල") == "Hello, வணக்கம் සිංහල"


def test_telugu_and_kannada_sister_scripts():
    assert T("నేను ఇంటికి వెళ్తున్నాను") == "நேநு இம்டிகி வெள்துந்நாநு"
    assert T("ನಾನು ಮನೆಗೆ ಹೋಗುತ್ತೇನೆ") == "நாநு மநெகெ ஹோகுத்தேநெ"


def test_what_is_left_of_a_sister_script_is_reported():
    assert leftover(T(MIX_C000)) == ""
    assert leftover("കൎ") != ""      # an archaic sign that has no Tamil letter stays as it was


def test_a_round_trip_of_the_tamil_letters_the_old_shift_used_is_the_identity():
    tamil = "வணக்கம் நண்பர்களே இன்று எப்படி இருக்கிறீர்கள் நாங்கள் எல்லோரும் நலமாக இருக்கிறோம்"
    shifted = "".join(chr(ord(c) - 0x0B80 + 0x0D00) if 0x0B80 <= ord(c) <= 0x0BFF else c for c in tamil)
    assert T(shifted) == tamil


# ---- coverage: every code point of each block is mapped or reported --------------------------------------------------------
# The offsets that have no Tamil letter, per script. A change here is a minor version (a letter that was left over is now mapped).
UNMAPPED_COUNT = {"MALAYALAM": 39, "TELUGU": 47, "KANNADA": 46}
# Offsets that a Tamil reader needs to be mapped in every script: independent vowels, consonants, vowel signs and the virama, digits.
CORE = (list(range(0x05, 0x0D)) + [0x0E, 0x0F, 0x10, 0x12, 0x13, 0x14] + list(range(0x15, 0x3A)) + [0x3E, 0x3F, 0x40, 0x41, 0x42]
        + [0x46, 0x47, 0x48, 0x4A, 0x4B, 0x4C, 0x4D] + list(range(0x66, 0x70)))


def block(name):
    return [chr(BASES[name] + off) for off in range(0x80)]


@pytest.mark.parametrize("name", sorted(BASES))
def test_every_letter_of_the_block_is_mapped_or_reported(name):
    for c in block(name):
        out = T(c)
        # Mapped: no letter of the three scripts is left. Not mapped: the letter is returned as it was, and `leftover` names it.
        assert (leftover(out) == "" and c not in out) or (out == c and leftover(out) == c), f"U+{ord(c):04X}"


@pytest.mark.parametrize("name", sorted(BASES))
def test_the_letters_a_tamil_reader_needs_are_mapped_in_every_script(name):
    unmapped = [f"U+{BASES[name] + off:04X}" for off in CORE if T(chr(BASES[name] + off)) == chr(BASES[name] + off)]
    # Telugu and Kannada have no vowel sign 0x43 handling gap in CORE, so the list must be empty for all three.
    assert unmapped == []


@pytest.mark.parametrize("name", sorted(BASES))
def test_the_count_of_unmapped_letters_is_pinned(name):
    assert sum(1 for c in block(name) if T(c) == c) == UNMAPPED_COUNT[name]


def test_the_output_never_holds_a_sister_script_letter_that_was_mapped():
    text = "".join(block("MALAYALAM") + block("TELUGU") + block("KANNADA"))
    out = T(text)
    assert set(leftover(out)) == {c for c in text if T(c) == c}


def test_text_without_a_sister_script_letter_is_returned_as_it_is():
    for s in ["", "abc 123", "வணக்கம்", "සිංහල", "العربية"]:
        assert T(s) == s and leftover(s) == ""


def test_the_public_names():
    assert sorted(texzel_trl.__all__) == ["BASES", "__version__", "leftover", "to_tamil"]
    assert set(BASES) == {"MALAYALAM", "TELUGU", "KANNADA"}
