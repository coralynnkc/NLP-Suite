"""Fail when a path in the Windows zip is too long to unzip or update under a user's AppData (#1653).

Windows without LongPathsEnabled stops at MAX_PATH: 259 characters plus the terminating null. Students unzip
the NLP Suite into folders such as

    C:\\Users\\<user name>\\AppData\\Local\\Programs\\NLP-Suite-windows-x64\\

(Explorer's "Extract all" adds the folder named after the zip), and the self-updater unpacks the next release
17 characters deeper than the install (docs/future-work.md §15). So a path inside the zip may be at most

    259 - len(that folder, with a 20-character user name) - 17

characters long. pyc files count too: Python writes them next to the .py at run time if the zip lacks them.

    python tests/zip_path_budget.py NLP-Suite-windows-x64.zip
"""

import sys
import zipfile

MAX_PATH = 259
USER_NAME = 20  # a long-ish Windows user name; most are shorter
INSTALL_DIR = "C:\\Users\\" + "u" * USER_NAME + "\\AppData\\Local\\Programs\\NLP-Suite-windows-x64\\"
UPDATE_STAGING = 17  # how much deeper the self-updater unpacks than the install


def budget(install_dir=INSTALL_DIR, staging=UPDATE_STAGING, max_path=MAX_PATH):
    """The longest path inside the zip that still unzips and updates under install_dir."""
    return max_path - len(install_dir) - staging


def too_long(names, limit):
    """(length, name) of every name longer than limit, longest first."""
    return sorted(((len(n), n) for n in names if len(n) > limit), reverse=True)


def main(argv):
    if len(argv) != 2:
        print(__doc__)  # noqa: T201
        return 2
    with zipfile.ZipFile(argv[1]) as zf:
        names = zf.namelist()
    limit = budget()
    longest = max(names, key=len)
    print(f"{argv[1]}: {len(names)} entries; longest {len(longest)} characters (budget {limit}): {longest}")  # noqa: T201
    over = too_long(names, limit)
    for length, name in over[:20]:
        print(f"::error::{length} characters: {name}")  # noqa: T201
    if over:
        print(  # noqa: T201
            f"::error::{len(over)} paths are longer than {limit} characters: unzipped under {INSTALL_DIR} "
            "they pass Windows' 260-character limit, or the update does (#1653). Shorten or remove them in "
            "build-installers.yml (see 'Remove files the zip does not need')."
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
