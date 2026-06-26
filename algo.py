

class Algo:
    def __init__(self, zones, connection_obj, start_name, end_name, sim, distances={}, extra_cost={}):
        self.zones = zones
        self.connection_obj = connection_obj
        self.start_name = start_name
        self.end_name = end_name
        self.sim = sim
        self.distances = distances
        self.extra_cost = extra_cost

    def start_distances(self):
        for zone_obj in self.zones.values():
            if zone_obj.prefix == "start_hub":
                self.distances[zone_obj.name] = 0
            else:
                self.distances[zone_obj.name] = float("inf")

    def start_extra_cost(self):
        for zone_obj in self.zones.values():
            self.extra_cost[zone_obj.name] = 0

    @staticmethod
    def cost_of(zone_t, value=False):
        if zone_t == "normal":
            return 1
        if zone_t == "priority" and value == False:
            return 0.99
        if zone_t == "priority":
            return 1
        if zone_t == "restricted":
            return 2

    def find_neighbors(self):
        neighbors = {}
        for name, zone_obj in self.zones.items():
            nei = []
            for conn in self.connection_obj.values():
                if zone_obj.name == conn.zone_a:
                    nei.append(conn.zone_b)
                neighbors[name] = nei

        return neighbors

    def run(self):
        previous = {}
        vesited = set()
        unvesited = set()
        neighbords = self.find_neighbors()
        for zone_obj in self.zones.values():
            unvesited.add(zone_obj.name)

        while unvesited:
            current = min(unvesited, key=lambda name: self.distances[name])
            for neigh in neighbords[current]:
                if self.zones[neigh].zone_t == "blocked":
                    continue
                if self.distances[current] + self.cost_of(self.zones[neigh].zone_t) + self.extra_cost[neigh] < self.distances[neigh]:
                    self.distances[neigh] = self.distances[current] + \
                        self.cost_of(
                            self.zones[neigh].zone_t) + self.extra_cost[neigh]
                    previous[neigh] = current
            unvesited.remove(current)
            vesited.add(current)

        return previous

    def path_finder(self, previous):
        zone = self.end_name
        path = []
        while zone is not self.start_name:
            path.append(zone)
            zone = previous[zone]
        path.append(self.start_name)

        return path[::-1]

    def add_penalty(self, path):
        for z in path:
            if self.zones[z].name is not self.start_name and self.zones[z].name is not self.end_name:
                self.extra_cost[z] += 1000

    def cost_of_path(self, path):
        path_cost = 0
        for zone in path:
            path_cost += self.cost_of(self.zones[zone].zone_t, True)   
        return path_cost     

    def merging_path(self):
        path_cond = {}
        for path in self.sim.paths:
            path_cost = 0
            num_priority = 0
            min_capacity = float("inf")
            i = 0
            for zone in path:
                path_cost += self.cost_of(self.zones[zone].zone_t, True)
                if min_capacity > self.zones[zone].max_drones:
                    min_capacity = self.zones[zone].max_drones
                if self.zones[zone].zone_t == "priority":
                    num_priority += 1
                if min_capacity > self.connection_obj[f"{path[i]}-{path[i+1]}"].max_link_capacity and i < len(path):
                    min_capacity = self.connection_obj[f"{path[i]}-{path[i+1]}"].max_link_capacity
            path_cond[f"{path}"] = {
                "path_cost": path_cost, "num_priority": num_priority, "min_capacity": min_capacity}

        return path_cond

    def mult_path_find(self):
        self.start_extra_cost()
        while True:
            self.start_distances()
            previous = self.run()
            new_path = self.path_finder(previous)
            if new_path in self.sim.paths:
                break
            if len(self.sim.paths) == 1:
                if self.cost_of_path(new_path) <= self.cost_of_path(self.sim.paths[0]) * 1.38 and len(new_path) <= len(self.sim.paths[0]) + 1:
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
            path_cond[f"{path}"]["min_capacity"],
            path_cond[f"{path}"]["num_priority"]))
        return path_cond
