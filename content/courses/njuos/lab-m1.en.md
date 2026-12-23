> This lab guide was compiled and adapted into prose by the HIANA Association from the official MiniLab M1 page of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the official page states the requirements, and this page adds background explanations and notes on the in-site judged version — it is not an official transcript. The lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M1] The Labyrinth Maze Game (In-Site Judged)

The fun of the computer world is that you can build anything you believe should be buildable. M1 is the warm-up lab — it looks like an Online Judge exercise, but it is a genuinely useful tool: a command-line maze game that drills command-line parsing and the "basic conventions" of UNIX command-line tools. This page covers the background, an overview of the official requirements, notes on the in-site judged version, the official judge and local workflow, and the AIGC policy.

### 1.1 Background: Rogue and the Command-Line Conventions

Rogue-like games trace back to the 1980 game Rogue: before graphical interfaces spread, programmers built entire imaginative worlds out of ASCII characters on the terminal. A "text adventure" lives on the command line and its conventions. On UNIX, the terminal is the basic interface between the user and the system; when you open one, the system starts a shell to parse and execute the commands we all know. For example, typing `cowsay -f dragon "Hello OS!"` in the terminal makes the shell hand this array of arguments to the main function of the cowsay program:

```text
argv = {"cowsay", "-f", "dragon", "Hello OS!", NULL}
```

The program parses the arguments and draws a fire-breathing ASCII dragon on the terminal. Long/short options, option aliases, exit codes — UNIX command-line tools follow a shared set of conventions, and this lab trains exactly that: read an interface written man-page style, and make your program follow the conventions.

What you build is a command-line "game backend" for a multiplayer Rogue-like game. The program itself is stateless: each run corresponds to one user operation and exits when done; all game state lives in files. This makes the system very flexible — with "front ends", two players can duel on one machine (WASD vs. HJKL), and it extends to network play (the server assigns player IDs per ssh connection). Front/back separation is a standard modern pattern: the backend owns logical correctness; the front end owns interaction and presentation.

The official lab page has an aside worth repeating: when this lab was designed, language models had just gained long-context reasoning — and by now Agentic AI has completely reshaped the world. The shape of the lab has not changed; what changed is who does it. The backend also answers "why keep state in files": once the process exits, memory is gone, and only files survive — the first system-level intuition this lab deliberately plants.

### 1.2 Overview of the Official Requirements

The official lab asks for a command-line tool labyrinth: load a maze from a file, display the player's position, support movement in the maze, plus command-line parsing, error handling, and a connectivity check. The interface is written man-page style:

```text
labyrinth [-m|--map FILE] [-p|--player ID] [--move DIRECTION] [--version]
```

- `--map` or `-m`: path to the map file;
- `--player` or `-p`: player ID (0–9);
- `--move`: direction to move (up, down, left, right);
- `--version`: print version information.

Arguments may be combined; bracketed arguments are optional; the long and short forms of one option mean the same thing. Feeling confused by the description above is normal: it is written in man-page format and hides the shared conventions of UNIX tools — POSIX spells out a set of conventions for command-line arguments; veterans know them by heart, and beginners are missing exactly that "language sense". Picking this as the warm-up lab is about installing that sense in week one.

Map file rules: a number of rows, each with the same number of characters; `#` is a wall, `.` is a free cell, and `0`–`9` are players (the digit is the ID); at most 100 rows and 100 columns; all free cells must be 4-connected — every free cell reachable from every other (cells occupied by players count as free). A legal map looks like this (two players already in place):

```text
#######
#..1..#
#...2.#
#.....#
#######
```

| Situation | Exit code |
| --- | --- |
| display map, successful move, --version alone | 0 |
| map file missing or unreadable | 1 |
| illegal character, ragged rows, over 100 rows/columns | 1 |
| player ID outside 0–9 | 1 |
| missing required argument, unknown option | 1 |
| free cells not connected | 1 |
| move target out of bounds, a wall, or another player | 1 |
| --version combined with other arguments | 1 |

Commands fall into three groups. Display (`--map` and `--player`, both required, either order, long/short equivalent): parse the map and print it verbatim. Move (add `--move`): move the given player one cell, only onto a free cell (not a wall or another player); if the player has no record on the map, first place it on the first free cell (scanning top to bottom, left to right for the first `.`), then perform the move. Version: the output must contain "Labyrinth Game" (the rest is yours); `--version` together with other arguments is an error.

Mind the POSIX convention on return values: main's return value is the command's status — 0 for success (EXIT_SUCCESS), nonzero for failure (EXIT_FAILURE). Unlike the Online Judge exercises you grew up with, a real system must fail fast on inputs that break the spec — error handling is the heart of this lab. A successful move must write the updated map back to the file: game state lives in files, your first practice of "files are persistent state".

### 1.3 The In-Site Judged Version: Doing the Lab in the Workbench

M1 ships with an in-site judging package: open the "[M1] Labyrinth Maze Game (In-Site Judge)" item in the course catalog to reach the assignment workbench. There are two problems — labyrinth (map display, version info, and every exit code) and labyrinth-move (player movement, placement, and map persistence); both edit the same labyrinth.c.

The only formal difference from the official lab: the official one is a standalone executable (you write main); for byte-exact checking of exit codes and map persistence, the read-only driver test_labyrinth_hiana.c provides main and passes the command line unchanged to your entry function:

```c
int labyrinth_entry(int argc, char *argv[]);
```

Your return value becomes the process exit code; the interface semantics are identical to the official lab — parsing the options and implementing everything remains your job. The judging conventions also pin down the ambiguous corners of the official text: `--version` (or `-V`) prints exactly one line `Labyrinth Game (hiana-1.0)` and returns 0; after a move command the driver prints the post-call content of the `--map` file for comparison — forgetting to write the file, or writing it even on failure, is exposed instantly. Judged output is compared byte for byte: a successful move should print nothing besides its exit code — expected outputs were produced by running the reference solution in the judging environment, and one extra character fails. The map files referenced by the cases (map-ok.txt, map-disc.txt, map-big.txt, and so on) ship with the starter code; you never need to craft maps yourself.

The judging environment matches the official judge (an Ubuntu container + gcc, single-file compile). Each problem has three levels of hints; "Run" lets you try your own input, "Submit" runs every case (including hidden ones). Time limit 2000 ms, memory limit 256 MB.

### 1.4 The Official Judge and Working Locally

To do the original lab on the official Online Judge (requires a Nanjing University email to receive a token):

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git
git pull origin M1      # fetch the M1 lab framework
# ... implement your labyrinth.c ...
make submit             # run inside the lab directory; TOKEN required
```

All labs live in one Git repository; the first clone gives you a nearly empty working directory (testkit/, oslab.mk, ...); when a lab is released, `git pull origin M1` fetches its framework. Tokens are mailed to your @smail.nju.edu.cn address; with TOKEN configured in the Makefile, run make submit inside the lab directory (not the repo root) — success echoes `Received OS2026-M1`, and pasting the token into the box at the top-left of the judge page shows your results. The default make also snapshots your code into .shadow — it preserves the evidence of your work; grading follows .shadow and the Git history.

The official judge runs an Ubuntu 22.04 container (gcc 11.4.0); it collects only what is in os-workbench/.git — no lab report needed. The Online Judge's defining trait is strictness: a compile error from the environment, the tiniest output difference — everything is caught; compile and run the testkit locally before submitting. Grading: Rejected (compile error or no tests passed) 10%; some easy tests 60%; all easy tests 80%; everything 100%; submitting before the soft deadline (April 5, 2026 for M1) earns +5%.

### 1.5 AIGC Policy and Hints

The AIGC policy matches the official one: parts of the lab unrelated to the OS (algorithm skeletons, utility scripts) may be AI-generated; for this lab specifically, the actual code beyond command-line parsing is also allowed to be AI-generated. But for the parts touching OS interfaces — here, file I/O and the failure paths — you may ask an AI how a syscall works, while making the calls, debugging, and observing the results yourself. The reason is blunt: those interfaces are the main content of the closed-book final, and the judge collects your code, not your understanding.

Hints: getopt_long (`<getopt.h>`) is the recommended way to handle long and short options; error handling (missing files, malformed input) is the point everyone skips when programming for Online Judges — return the correct error code on every failure path, with a meaningful message. The testkit is a pleasure to use — cherish it and keep the testing habit — but it is teaching-grade and incomplete; in real projects pick a mature test framework. The same policy applies to the in-site judged version: the workbench does not ban AI, but walk every exit-code and persistence path with your own hands — one run of each path beats ten readings of the statement.
