*This project has been created as part of the 42 curriculum by mhadir.*

# fly_in

## Description

`fly_in` is a drone routing simulator written in pure Python (no graph
libraries). Given a map of zones connected by links, it routes a fleet of
drones from a unique **start** zone to a unique **end** zone in the fewest
possible simulation turns, while respecting:

- **Zone types**: `normal` (1 turn), `priority` (1 turn, preferred by the
  algorithm), `restricted` (2-turn transit, no waiting mid-flight), and
  `blocked` (never enterable).
- **Capacity limits**: `max_drones` per zone and `max_link_capacity` per
  connection, with the start/end zones exempt from the occupancy limit.
- **Turn-by-turn scheduling**: drones move simultaneously, free up space
  when they leave a zone, and wait when a move isn't currently possible.

The project is fully object-oriented and split into one class per
responsibility:

- `Parse` — reads and validates the map file, builds zones/connections.
- `Zone` / `Connection` / `Drone` — data objects for the simulation.
- `Algo` — Dijkstra-based pathfinder that also discovers and ranks
  alternative paths so drones can be spread across several routes.
- `Simulation` — the turn engine that moves drones while enforcing every
  capacity and movement rule.
- `Color` — maps zone colors to ANSI truecolor escape codes for the
  terminal output.

## Instructions

**Requirements**: Python 3.10+, `flake8`, `mypy`.

```bash
make install   # installs flake8 and mypy
make run ARG=path/to/map.txt   # runs the simulation on a given map
make debug ARG=path/to/map.txt # runs main.py under pdb
make lint       # flake8 + mypy (project-mandated flags)
make clean      # removes __pycache__ and .mypy_cache
```

The map file path is passed as the first argument (see `ARG=` above, or run
`python3 main.py path/to/map.txt` directly). The program prints one line per
simulation turn, listing every drone movement as `D<id>-<zone>` (or
`D<id>-<connection>` while a drone is in transit through a restricted
zone), each zone name colored according to its configured color. The final
line printed is `num_turns: <total>`.

## Algorithm choices and implementation strategy

**Pathfinding (`Algo`)**: a hand-written Dijkstra runs over the zone graph,
where the cost of entering a zone is 1 for `normal`/`priority` and 2 for
`restricted`; `blocked` zones are simply excluded as neighbors. Because the
project requires spreading drones across multiple routes rather than
funneling everyone through a single shortest path, `mult_path_find`
repeatedly re-runs Dijkstra: after each path is found, every zone on that
path gets a heavy artificial penalty (`add_penalty`) added to
`extra_cost`, so the next run is pushed toward a different route. Found
paths are kept as long as they aren't longer than the very first
(shortest) path by more than one extra zone, which prevents the algorithm
from accepting routes so long they would hurt the total turn count.

Once a set of candidate paths is collected, `merging_path` computes, for
each one, its total movement cost, how many priority zones it passes
through and its bottleneck capacity (the smallest `max_drones` /
`max_link_capacity` along the route). Paths are then sorted by
`(path_cost, num_priority, min_capacity)`, so the cheapest and most
priority-zone-friendly paths are filled first. In `main.py`, drones are
assigned to paths in that sorted order, up to each path's bottleneck
capacity, before moving on to the next path.

**Simulation (`Simulation`)**: every turn, the engine first resets and
recomputes how many drones are currently in transit on each connection
(`mark_in_transit_connections`), so capacity checks for that turn account
for drones already committed to a link. For each drone:

- A drone already `in_transit` (mid-flight to a restricted zone) is forced
  to land this turn — it cannot wait on the connection.
- Otherwise, the drone tries to move onto its next zone only if both the
  destination zone has free capacity and the connection isn't saturated.
  If either is full, the drone simply waits (it's omitted from that turn's
  log, matching the required output format).
- Moving into a `restricted` zone (other than the end zone) puts the drone
  into the `in_transit` status for one extra turn instead of completing
  the move immediately, modeling the 2-turn cost.
- Reaching the end zone marks the drone as `delivered` and removes it from
  further tracking.

This greedy, capacity-aware scheduling lets independent drones move every
turn whenever physically possible, which is what minimizes the total
number of turns. The simulation loop runs until every drone has been
delivered, printing one colored move log per turn as it goes.

**Visual representation**: the terminal output itself is the visual layer
required by the subject — `Color.pint_zone` wraps every zone name in an
ANSI 24-bit truecolor escape sequence (`\033[38;2;r;g;bm...\033[0m`) using
the color declared for that zone in the map file, so each line of the
simulation log shows, at a glance, which zones each drone is moving
between turn by turn.

## Resources
- [YouTube – Djixtra algorithm explain](https://youtu.be/GazC3A4OQTE?si=xyoB0C2XEuJU8fEp)
- [W3Schools – Python RegEx](https://www.w3schools.com/python/python_regex.asp)

**AI usage**:
AI was used to understand how regex character classes and capturing groups work,
and to walk through the Dijkstra-based pathfinding algorithm and its path-ranking logic.