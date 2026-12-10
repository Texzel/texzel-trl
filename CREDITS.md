# Credits

## Code and data

None from outside. The mapping table in `src/texzel_trl/__init__.py` is original work of this project. The package has no run time dependency.

## Ideas it builds on

* The Unicode standard. The Malayalam, Telugu and Kannada blocks and the Tamil block follow the same order of letters, so a letter sits at the same offset in each block. The table uses this.
* indic_transliteration and Aksharamukha were looked at. Neither is a dependency. Both are larger than this package needs, and this table is fully tested.

## Test text

The tests use short phrases written for this project. No recording, corpus or third party text is included.
