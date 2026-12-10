# Changelog

This project follows semantic versioning. A `0.x` version may still break between minor versions. A change that maps a letter that used to be left over is a minor change. A change to an existing mapping is a major change after 1.0.0, because it changes the output for the same input.

## 0.1.0

First release. The code and the tests come from the speech router of the Texzel box stack, unchanged except for the module name and `__version__`.

* `to_tamil(text)` writes Malayalam, Telugu and Kannada letters as Tamil letters.
* `leftover(text)` lists the characters that are still in one of the three scripts.
* `BASES` holds the first code point of each block.
