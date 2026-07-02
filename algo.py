from zone import Zone
from connection import Connection
from simulation import Simulation


class Algo:
    def __init__(self, zones: dict[str, Zone],
                 connection_obj: dict[str, Connection], start_name: str,
                 end_name: str, sim: Simulation) -> None:
        """Dijkstra-based pathfinder building one or more drone paths."""
        self.zones = zones
        self.connection_obj = connection_obj
        self.start_name = start_name
        self.end_name = end_name
        self.sim = sim
        self.distances: dict = {}
        self.extra_cost: dict = {}

    def start_distances(self) -> None:
        """Reset distances: 0 for the start zone, infinity for the rest."""
        for zone_obj in self.zones.values():

            if zone_obj.prefix == "start_hub":
                self.distances[zone_obj.name] = 0

            else:
                self.distances[zone_obj.name] = float("inf")

    def start_extra_cost(self) -> None:
        """Reset the penalty cost of every zone to 0."""
        for zone_obj in self.zones.values():
            self.extra_cost[zone_obj.name] = 0

    @staticmethod
    def cost_of(zone_t: str, value: bool = False) -> float:
        """Return the turn cost of entering a zone type."""
        if zone_t == "normal":
            return 1
        if zone_t == "priority" and value is False:
            return 0.99
        if zone_t == "priority":
            return 1
        if zone_t == "restricted":
            return 2
        return 0.0

    def find_neighbors(self) -> dict[str, list[str]]:
        """Return, for each zone, the list of reachable neighbor zones."""
        neighbors: dict = {}
        for name, zone_obj in self.zones.items():
            nei = []
            for conn in self.connection_obj.values():
                if zone_obj.name == conn.zone_a:
                    nei.append(conn.zone_b)
                neighbors[name] = nei

        return neighbors

    def run(self) -> dict[str, str]:
        """Run Dijkstra and return the previous-zone map for the path."""
        previous: dict = {}
        vesited: set = set()
        unvesited: set = set()
        neighbords: dict[str, list[str]] = self.find_neighbors()
        for zone_obj in self.zones.values():
            unvesited.add(zone_obj.name)

        while unvesited:
            current: str = min(
                unvesited, key=lambda name: self.distances[name])
            for neigh in neighbords[current]:
                if self.zones[neigh].zone_t == "blocked":
                    continue
                if self.distances[current] + \
                        self.cost_of(self.zones[neigh].zone_t) + \
                        self.extra_cost[neigh] < self.distances[neigh]:

                    self.distances[neigh] = self.distances[current] + \
                        self.cost_of(
                            self.zones[neigh].zone_t) + self.extra_cost[neigh]
                    previous[neigh] = current
            unvesited.remove(current)
            vesited.add(current)

        return previous

    def path_finder(self, previous: dict[str, str]) -> list[str]:
        """Rebuild the path from start to end using the previous-zone map."""
        zone: str = self.end_name
        path: list = []
        while zone != self.start_name:
            path.append(zone)
            try:
                zone = previous[zone]
            except KeyError:
                raise ValueError("Error: impossible config")
        path.append(self.start_name)

        return path[::-1]

    def add_penalty(self, path: list[str]) -> None:
        """Penalize a path's zones so the next Dijkstra run avoids it."""
        for z in path:
            if self.zones[z].name != self.start_name and \
                    self.zones[z].name != self.end_name:

                self.extra_cost[z] += 1000

    def cost_of_path(self, path: list[str]) -> float:
        """Return the total turn cost of a given path."""
        path_cost: float = 0
        for zone in path:
            path_cost += self.cost_of(self.zones[zone].zone_t, True)
        return path_cost

    def merging_path(self) -> dict:
        """Compute cost, priority count and capacity for each path."""
        path_cond = {}
        for path in self.sim.paths:
            path_cost: float = 0
            num_priority = 0
            min_capacity = float("inf")
            i = 0
            for zone in path:
                con = f"{path[i]}-{path[i+1]}"
                path_cost += self.cost_of(self.zones[zone].zone_t, True)
                if min_capacity > self.zones[zone].max_drones:
                    min_capacity = self.zones[zone].max_drones
                if self.zones[zone].zone_t == "priority":
                    num_priority += 1
                if min_capacity > self.connection_obj[con].link_capacity and \
                        i < len(path):
                    min_capacity = self.connection_obj[con].link_capacity
            path_cond[f"{path}"] = {
                "path_cost": path_cost, "num_priority": num_priority,
                "min_capacity": min_capacity}

        return path_cond

    def mult_path_find(self) -> dict:
        """Discover and rank multiple paths from start zone to end zone."""
        self.start_extra_cost()
        while True:
            self.start_distances()
            previous = self.run()
            new_path = self.path_finder(previous)
            if new_path in self.sim.paths:
                break
            if len(self.sim.paths) >= 1:
                if len(new_path) <= len(self.sim.paths[0]) + 1:
                    self.sim.paths.append(new_path)
                else:
                    self.add_penalty(new_path)
                    continue
            if len(self.sim.paths) == 0:
                self.sim.paths.append(new_path)
            self.add_penalty(new_path)
        path_cond = self.merging_path()
        self.sim.paths = sorted(self.sim.paths, key=lambda path: (
            path_cond[f"{path}"]["path_cost"],
            -path_cond[f"{path}"]["num_priority"],
            -path_cond[f"{path}"]["min_capacity"]))
        return path_cond
