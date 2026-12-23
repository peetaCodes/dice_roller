# Universal Dice

A Python dice roller that lets you roll as many dice as you need, give each die its own number of faces, repeat each roll, and optionally translate numeric results into custom text labels.

## Features

- Roll one or several dice in a single call.
- Give each die a different number of faces.
- Roll every die multiple times.
- Map face numbers to custom labels, either with one mapping shared by all dice or with a separate mapping for each die.
- Supply mappings directly as JSON text or load them from a JSON file.

**Python requirement:** Python 3.15 or newer.

## Installation

Install with PyPI:

On **Linux/macOS**
```bash
pip install universal-dice
```
On **Winows**
```powershell
python.exe -m pip install universal-dice
```

This assumes the distribution name in `pyproject.toml` is `universal-dice`. If that name is unavailable on PyPI, choose another valid, unique distribution name and use it in the installation command.

## Command-line usage

Run it as a **stand-alone**:

```bash
dice_roll [OPTIONS] [SIDES ...]
```

... or as a python module:

On **Linux/macOS**
```bash
python3 -m dice_roll [OPTIONS] [SIDES ...]
```
On **Windows**
```bash
python.exe -m dice_roll [OPTIONS] [SIDES ...]
```

### Positional arguments

| Argument | Description | Default |
|---|---|---:|
| `SIDES` | Number of faces on each die. Supply one integer per die, in the order the dice should be rolled. | `6` (one six-sided die) |

### Options

| Option | Description | Default |
|---|---|---|
| `-h`, `--help` | Show the help message and exit. | — |
| `-r ROLLS`, `--rolls ROLLS` | Number of times to roll **each** die. | `1` |
| `-s SEP`, `--sep SEP` | Separator between consecutive results printed for the same die. | `", "` |
| `-m MAP`, `--map MAP` | A JSON mapping object, or the path to a JSON file containing one. | No mapping |

Each die is reported separately. When more than one roll is requested, the output labels each die with its position (`#1`, `#2`, and so on). `--sep` joins the repeated results for an individual die; it does not combine the output lines for different dice.

### Mapping format

A mapping associates a die's numeric face values with text labels. Face numbering starts at **1**: the first item in a mapping represents face 1, the second item represents face 2, and so on.

There are two supported mapping layouts.

#### One mapping shared by every die

Use the reserved key `"faces"`:

```json
{
  "faces": ["one", "two", "three", "four", "five", "six"]
}
```

Every die uses this same list. Any other keys in the object are ignored when `"faces"` is present. The list must contain a label for every face that might be rolled by any die.

Example:

```bash
python dice_roll.py 6 4 --rolls 3 --map '{"faces":["one","two","three","four","five","six"]}'
```

#### A separate mapping for each die

When the object has no `"faces"` key, each key's value maps one die. The first mapping in JSON insertion order applies to the first die in `SIDES`, the second mapping applies to the second die, and so on.

```json
{
  "coin": ["heads", "tails"],
  "d3": ["first", "second", "third"]
}
```

Example:

```bash
python dice_roll.py 2 3 --map '{"coin":["heads","tails"],"d3":["first","second","third"]}'
```

In this per-die format, do not use `"faces"` as a key: that name selects the shared-mapping format.

#### Loading a mapping from a file

Save either JSON layout to a `.json` file, then pass its path to `--map`:

```bash
python dice_roll.py 5 4 3 --map .\maps\dice_map.json --rolls 4
```

### Examples

| Command | Description |
|---|---|
| `py dice_roll.py` | Roll one six-sided die once. |
| `py dice_roll.py 7 --rolls 20` | Roll one seven-sided die twenty times. |
| `py dice_roll.py 6 6` | Roll two six-sided dice once each. |
| `py dice_roll.py 6 --rolls 4 --sep " / "` | Roll one six-sided die four times, separating its results with ` / `. |
| `py dice_roll.py 2 3 --map '{"coin":["heads","tails"],"d3":["first","second","third"]}'` | Roll a two-sided die and a three-sided die, using a different text mapping for each. |
| `py dice_roll.py 5 4 3 --map .\maps\dice_map.json --rolls 4` | Roll a five-sided, four-sided, and three-sided die four times each, loading the mapping from a file. |

The inline JSON examples use quoting suitable for bash and typical POSIX shells. In `cmd.exe`, quoting rules differ; using a JSON file avoids most shell-quoting problems.

## Python API

The module exposes three public functions:

```python
from dice_roll import map_rolls, roll, roll_dice
```

### `roll_dice(rolls=1, sides=6)`

Rolls one die repeatedly and returns a flat list containing one integer per roll. For a die with `sides=6`, each result should be in the inclusive range 1–6.

```python
results = roll_dice(rolls=3, sides=6)
```

### `map_rolls(face_map, rolls)`

Translates a sequence of numeric roll results into text labels using a single face-label sequence. The first label corresponds to face 1.

```python
labels = map_rolls(["heads", "tails"], [1, 2, 1])
# ["heads", "tails", "heads"]
```

### `roll(sides=None, rolls=1, mapping=None)`

Rolls one or more dice and optionally maps the results. `sides` is an ordered sequence containing one face count per die. If omitted, it defaults to one six-sided die.

The return value is nested: the outer list contains one item per die, and each inner list contains that die's results across the requested number of rolls. Without a mapping, the inner items are integers; with a mapping, they are strings.

```python
# Two dice, rolled twice each:
results = roll(sides=[6, 8], rolls=2)

# A coin and a three-sided die, each rolled once:
labels = roll(
    sides=[2, 3],
    rolls=1,
    mapping={
        "coin": ["heads", "tails"],
        "d3": ["first", "second", "third"],
    },
)
```

For `roll()`, `mapping` may be a mapping dictionary, a JSON string, or a path to a JSON file. The same `"faces"` and per-die mapping rules described above apply.

## Documentation

Read it on [readthedocs](https://UniversalDice.readthedocs.io/en/latest/)
