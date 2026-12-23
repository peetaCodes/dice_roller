from pathlib import Path
import sys

# Add the repository root so Sphinx can import dice_roll.py directly.
# The documentation build installs only its own dependencies; it does not
# pip-install the project, whose Requires-Python metadata is >=3.15.
projectRoot = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(projectRoot / "src"))

project = "Universal Dice"
author = "peetaCodes"
release = "0.0.1a1"

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

source_suffix = {
    ".md": "markdown",
    ".rst": "restructuredtext",
}
root_doc = "index"

html_theme = "alabaster"
autodoc_typehints = "description"
