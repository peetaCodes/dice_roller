from random import randint
from pathlib import Path
from json import loads, JSONDecodeError

from typing import List, Tuple, Iterable, Dict, Any
from collections.abc import Mapping, Sequence

def _resolve_map(map_text:str|Path) -> Mapping[str, Sequence[str]]:
    if isinstance(map_text, Path):
        map_text = map_text.resolve().read_text()
        
    elif map_text.endswith(".json"): # if map_text is a string path, resolve it first, then read.
        file = Path(map_text).resolve()
        if not file.exists():
            raise FileNotFoundError(f"specified map not found: '{file}'.")
        map_text = Path(map_text).resolve().read_text()
    
    try:
        mapping = loads(map_text, array_hook=tuple)
    except JSONDecodeError as e:
        raise ValueError("syntax error in specified map. Is the map proper JSON?") from e
        
    return mapping

def roll_dice(rolls: int = 1, sides: int = 6) -> list[int]:
    """Roll a single die a specified number of times.

    Args:
        rolls: Number of independent rolls to perform.
        sides: Number of faces on the die. The resulting face
            values range from 1 to `sides`, inclusive.

    Returns:
        A list containing the result of each roll, in the order
        in which the rolls were performed.

    Raises:
        ValueError: If `rolls` is negative or `sides` is less
            than 1.

    Examples:
        >>> roll_dice()
        [4]
        >>> roll_dice(rolls=3, sides=6)
        [2, 5, 1]
        >>> roll_dice(rolls=2, sides=20)
        [13, 7]
    """
    results: List[int] = [] 
    for i in range(rolls):
        results.append(randint(1, sides))
        
    return results
    
def map_rolls(
    face_map: Sequence[str],
    rolls: Sequence[int]
) -> list[str]:
    """Translate numeric roll results into their corresponding text labels.

    Each numeric result is interpreted as a one-based face number:
    result 1 corresponds to the first element of `face_map`,
    result 2 to its second element, and so on.

    Args:
        face_map: Ordered sequence of text labels, one for each
            mapped face of the die.
        rolls: Ordered sequence of numeric roll results to translate.

    Returns:
        A list containing the corresponding text labels, in the
        same order as the supplied numeric results.

    Raises:
        ValueError: If any roll result is less than 1 or exceeds
            the number of available labels.

    Examples:
        >>> map_rolls(
        ...     ["heads", "tails"],
        ...     [1, 2, 1]
        ... )
        ['heads', 'tails', 'heads']
    """
    mapped_rolls: List[str] = []
    for roll in rolls:
        mapped_rolls.append(face_map[roll - 1])
    return mapped_rolls
    

def roll(
    sides: Sequence[int] | None = None,
    rolls: int = 1,
    mapping: Mapping[str, Sequence[str]] | str | Path | None = None
) -> list[list[int]] | list[list[str]]:
    """Roll one or more dice, optionally translating their results into text.

    Each die can have a different number of faces and is rolled
    independently the requested number of times.

    Args:
        sides: Ordered sequence containing the number of faces
            for each die. Each element represents a separate die.
            If None, one six-sided die is used.
        rolls: Number of times to roll each die.
        mapping: Optional mapping configuration. It can be:
            - A dictionary containing face-label sequences.
            - A JSON string representing such a dictionary.
            - A path to a JSON file containing such a dictionary.

            There are two supported dictionary layouts:

            1. A dictionary containing a "faces" key. Its value
               provides the same face mapping for every die.
               All other keys are ignored.

            2. A dictionary without a "faces" key. Each value
               provides the mapping for one die, in dictionary
               insertion order. The first mapping applies to the
               first die, the second to the second die, and so on.

    Returns:
        A nested list containing the results of every die.

        The outer list contains one element per die, in the
        original order of `sides`. Each inner list contains the
        results of that die's individual rolls.

        Without a mapping, the inner elements are integers.
        With a mapping, they are strings.

    Raises:
        FileNotFoundError: If the specified mapping file does not exist.
        json.JSONDecodeError: If the supplied JSON text is malformed.
        ValueError: If the dice configuration or mapping is invalid,
            or if the requested number of rolls is negative.

    Examples:
        >>> roll()
        [[4]]

        >>> roll(sides=[6, 8], rolls=3)
        [[2, 5, 1], [7, 3, 8]]

        >>> roll(
        ...     sides=[2, 3],
        ...     rolls=1,
        ...     mapping={
        ...         "coin": ["heads", "tails"],
        ...         "d3": ["first", "second", "third"]
        ...     }
        ... )
        [['heads'], ['second']]
    """
    
    if sides is None:
        sides = [6]
        
    if mapping:
        if not isinstance(mapping, dict):
            mapping = _resolve_map(mapping)
              
        keys = tuple(mapping.keys())
        if "faces" in keys: key = "faces" # if theres a "faces" key in the file, that should be used for every dice;
        else: key = "" # otherwise, the keys are for one dice each, don't override.
        
        if not key and len(keys) < len(sides):
            raise IndexError(f"The map is one-key-per-dice, but it contains keys {len(keys)} and {len(sides)} got rolled.\n There shuold be {len(sides)} or more keys (or include a \"faces\" key, used for EVERY dice)")
    
    results: list[list[int]] = []
    for dice_sides in sides:
        results.append(roll_dice(rolls, dice_sides))
           
    if mapping:
        mapped_results = []
        for i, rolls in enumerate(results):
            mapped_results.append(
                map_rolls(mapping[key or keys[i]], rolls)
            )
        return mapped_results
        
    return results
    
def main():
    import sys
    import traceback
    import argparse
    import textwrap
    
    def cli_excepthook(e_type, e_value, tb):
        if e_type in (KeyboardInterrupt, JSONDecodeError):
            sys.__excepthook__(e_type, e_value, tb)
        if e_type == ValueError and isinstance(e_value.__cause__, JSONDecodeError):
            orig_exc = e_value.__cause__
            
            print("Error:", e_value, file=sys.stderr)
            print("\nOriginal JSONDecoder exception was:", file=sys.stdout)
            traceback.print_exception(type(orig_exc), orig_exc, orig_exc.__traceback__, file=sys.stderr)
        else:
            #print("Error:", e_value, file=sys.stderr)
            sys.__excepthook__(e_type, e_value, tb)
            
    sys.excepthook = cli_excepthook
    
    parser = argparse.ArgumentParser(
    prog='Dice Roller',
    description=textwrap.dedent('''\
        This program runs as many dices as you want, each with as many sides as you want,
        optionally mapping results with a dice:result->string map.'''),
    epilog=textwrap.dedent('''\
        Examples:
        python dice_roll.py                                                                  : rolls a d6 one time
        python dice_roll.py 7 --rolls 20                                                     : rolls one d7 dice twenty times
        python dice_roll.py 6 6 --sep ", the next dice rolled: "                             : rolls two d6 one time, separating the results with a custom string.
        python dice_roll.py 20 5 -r 2 --map '{"faces": ["one","2","three","4","foo",...]}'   : rolls a d20 and d5 two times, mapping the resulting numbers of BOTH die
                                                                                               to the values in the map (key must be named "faces", others if any ignored).
        python dice_roll.py 2 3 -m '{"dice1":["one","two"],"foo":["first","second","third"]}': rolls one two-sided dice and one three-sided dice one time,
                                                                                               mapping the results of dice #1 to the values in 'dice1'
                                                                                               and the reults of dice #2 to the values in 'foo'. Keys cannot be named "faces".
        python dice_roll.py 5 4 3 -m /maps/dice_map.json --rolls 4                           : rolls a d5, d4 and d3 four times loading the map from a JSON file.'''),
    formatter_class=argparse.RawDescriptionHelpFormatter
    )
        
    parser.add_argument("sides", type=int, nargs='*', default=[6], help="the number of sides of the dice/die. default=6")
    parser.add_argument("-r", "--rolls", type=int, default=1, help="the number of rolls. default=1")
    parser.add_argument("-s", "--sep", default=", ", help="string to separate results for each dice when mulitple die are rolled. default=\", \"")
    parser.add_argument("-m", "--map", help="JSON file or JSON dict in the format {\"faces\": [\"face1value\", \"face2value\", ...]} } or {\"<dice1>\":[\"face1value\", ...], \"<dice2>\":[...], ...}")
    args=parser.parse_args()
 
    
    results = roll(args.sides, args.rolls, args.map)
        
    for i, result in enumerate(zip(*results)):
        if args.rolls>1: print(f"#{str(i+1).zfill(len(str(args.rolls)))}: ", end="")
        print(*result, sep=args.sep)
        
    return 0
    
    
if __name__ == "__main__":   
    sys.exit(main())