

class Algo:
    def __init__(self, zones, connection_obj, start_name, end_name):
        self.zones = zones
        self.connection_obj = connection_obj
        self.start_name = start_name
        self.end_name = end_name

    def start_distances(self, distances):
        for zone_obj in self.zones.values():
            if zone_obj.prefix == "start_hub":
                distances[zone_obj.name] = 0
            else:
                distances[zone_obj.name] = float("inf")

    @staticmethod
    def cost_of(zone_t):
        if zone_t == "normal":
            return 1
        elif zone_t == "priority":
            return 0.99
        elif zone_t == "restricted":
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
        distances = {}
        previous = {}
        self.start_distances(distances)
        vesited = set()
        unvesited = set()
        neighbords = self.find_neighbors()
        for zone_obj in self.zones.values():
            unvesited.add(zone_obj.name)

        while unvesited:
            current = min(unvesited, key=lambda name: distances[name])
            for neigh in neighbords[current]:
                if self.zones[neigh].zone_t == "blocked":
                    continue
                if distances[current] + self.cost_of(self.zones[neigh].zone_t) < distances[neigh]:
                    distances[neigh] = distances[current] + \
                        self.cost_of(self.zones[neigh].zone_t)
                    previous[neigh] = current
            unvesited.remove(current)
            vesited.add(current)
            print(unvesited)

        return previous

    def path_finder(self, previous):
        zone = self.end_name
        path = []
        while zone is not self.start_name:
            path.append(zone)
            zone = previous[zone]
        path.append(self.start_name)
        
        return path[::-1]
    


