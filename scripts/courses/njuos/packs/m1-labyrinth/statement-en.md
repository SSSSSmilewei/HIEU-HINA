## Background

Rogue-like games date back to the 1980 game *Rogue*: in an era before graphical interfaces, programmers built entire worlds out of ASCII characters on the terminal. The command-line terminal is the basic interface to UNIX, and command-line tools all follow a set of "basic conventions" — long/short options, option aliases, and exit codes. This problem (adapted from MiniLab M1 of Nanjing University's Operating Systems course, Spring 2026) asks you to build the backend of a real command-line maze game, practicing the two signature skills of UNIX tools: command-line parsing and error handling.

## Task

Implement the function `labyrinth_entry` (the driver `test_labyrinth_hiana.c` provides `main` for you and passes the command line through unchanged). The full command-line interface is:

```text
labyrinth [-m|--map FILE] [-p|--player ID] [--move DIRECTION] [--version]
```

The in-house judging conventions (consistent with the official lab; ambiguous points of the original are pinned down here):

- `--version` or `-V`: print exactly one line `Labyrinth Game (hiana-1.0)` and return 0. If it appears together with any other argument, return 1.
- Display command (`--map` and `--player` given, no `--move`): load the map and print it verbatim, return 0. Both `--map` and `--player` are required (in either order); short and long forms are equivalent (`-m`/`--map`, `-p`/`--player`).
- Move command (`--move DIRECTION` with direction one of `up`/`down`/`left`/`right`): move the given player one cell; on success return 0 and **write the updated map back to the map file**. If the target is out of bounds, a wall, or another player's cell, return 1 (the file stays unchanged). An invalid direction returns 1.
- The player ID must be a single character `0`-`9`; otherwise return 1.
- Return 1 if the map file does not exist, cannot be opened, contains an illegal character, has rows of unequal length, or exceeds 100 rows or 100 columns.
- All free cells of the map (including cells occupied by players) must be 4-connected (adjacent up/down/left/right); otherwise return 1.
- When moving a player that has no record on the map: first place the player on the **first free cell** (scanning top to bottom, left to right for the first `.`), then perform this move.
- Any input that does not follow the specification — unknown options, missing required arguments — returns 1.

## Input

This is a C official-test problem (ctest). The driver passes each case's command-line arguments to your `labyrinth_entry`; standard input is unused. Several map files (`map-ok.txt`, ...) are provided in the starter `files/` and referenced by the cases.

## Output

The driver first forwards everything you print to stdout, then prints one line `==exit <rc>==` where `rc` is the return value of `labyrinth_entry`. If the command line contains `--move`, the driver additionally prints the content of the `--map` file **after** the call (to check persistence). Expected outputs were produced by running the reference solution in the judging environment and are compared byte for byte.

## Examples

Take `map-ok.txt` (rows `#######`, `#..1..#`, `#...2.#`, `#.....#`, `#######`):

- Case arguments `--map map-ok.txt --player 1`: the five-by-seven map is printed verbatim, followed by `==exit 0==`.
- Case arguments `--map map-ok.txt --player 3 --move up`: prints `==exit 1==` (player 3 is not on the map, so it is placed on the first free cell (1,1); moving up goes out of bounds, the move fails) — and the map file printed afterwards is unchanged.
- Case arguments `--version`: prints `Labyrinth Game (hiana-1.0)` and `==exit 0==`.

## Notes

- Map file format: every row has the same number of characters; `#` is a wall, `.` is a free cell, and a digit character is a player.
- The official lab uses `getopt_long` for long/short options (`<getopt.h>`); error handling is the heart of this lab — return the correct exit code on every failure path.
- The official lab builds a standalone executable; the in-house version replaces `main` with a driver-provided entry function with identical semantics.

## Constraints

- Maps are at most 100 rows by 100 columns; cases only reference map files already present in the starter directory.
- Time limit 2000 ms, memory limit 256 MB.
