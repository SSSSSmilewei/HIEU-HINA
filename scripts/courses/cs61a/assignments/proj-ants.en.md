# Project 3: Ants vs. Some Bees

> This page is rewritten by the HINAA (海纳协会) based on the official project description and is not a translation of the original; when working on the project, please treat the official original as authoritative (see the links at the bottom of the page).

## Introduction

This is a tower defense game: bees fly in from one end of a tunnel and try to break into the nest of the ants' queen. You place different kinds of ants in the tunnel's places (`Place`) to hold off the bees. Each ant costs food to place and has its own abilities. If the bees reach the nest, you lose; if you hold off all the bees, you win.

The whole game is organized in an object-oriented style: `GameState` (the game state), `Place` (a place), `Insect` (an insect) and its subclasses `Ant` and `Bee`. Every kind of ant is a subclass of `Ant` that overrides only the parts that make it different.

## What You Will Write

All code goes in `ants.py`.

**Phase 1: Basic Gameplay**

| Problem | Description |
|---|---|
| 0 | Read the starter code and answer the conceptual questions about the classes. |
| 1 | Give ants a food cost and implement `HarvesterAnt`, which produces food. |
| 2 | Complete `Place.__init__` so that each place remembers its entrance (the place bees fly in from). |
| 3 | Make `ThrowerAnt` find the nearest bee and throw a leaf at it. |

**Phase 2: More Ants**

| Problem | Description |
|---|---|
| 4 | `ShortThrower` and `LongThrower`: they can only attack bees within a certain range of distances. |
| 5 | `FireAnt`: when it takes damage, it in turn damages all the bees in the same place. |
| 6 | `WallAnt`: has high armor and is used to block the way. |
| 7 | `HungryAnt`: swallows a bee in the same place, then spends several turns digesting. |
| 8 | The container ants `ContainerAnt` and `ProtectorAnt`: they can share a place with another ant and shield it from the bees' attacks. |
| 9 | `TankAnt`: a container ant that both protects the ant sharing its place and damages the bees in that place. |

**Phase 3: Water and Might**

| Problem | Description |
|---|---|
| 10 | The new place type `Water`: only waterproof insects can be placed in it; any other insect placed there drowns. |
| 11 | `ScubaThrower`: a thrower ant that can survive underwater. |
| 12 | `QueenAnt`: the queen is a thrower ant, and on every action she also doubles the damage of all the ants behind her in the tunnel (each ant can be doubled only once). |

There are also four optional extra-credit challenge problems.

## How to Work on It

1. Download the starter code and unzip it. After finishing each problem, run `python3 ok -q problem_number --local`.
2. Run `python3 gui.py` to play the game in a browser.
3. Knowledge used: objects, attributes, inheritance (Lectures 18–21). We recommend finishing Lab 6 and Lab 7 before starting.
