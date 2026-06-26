class Simulation:
    def __init__(self, zones, connection_obj, drones, nb_drones, start_name,
                 end_name, paths=[], current_turn=0, delivered_count=0):
        self.zones = zones
        self.connection_obj = connection_obj
        self.drones = drones
        self.nb_drones = nb_drones
        self.start_name = start_name
        self.end_name = end_name
        self.paths = paths
        self.current_turn = current_turn
        self.delivered_count = delivered_count

    def print_move_log(self, move_log):
        print(" ".join(f"D{id_d}-{dest}" for id_d, dest in move_log.items()))

    def reset_connection_drone(self):
        for conn in self.connection_obj.values():
            conn.drone_in = 0

    def find_connection_key(self, zone_a, zone_b):
        if f"{zone_a}-{zone_b}" in self.connection_obj:
            return f"{zone_a}-{zone_b}"
        if f"{zone_b}-{zone_a}" in self.connection_obj:
            return f"{zone_b}-{zone_a}"
        raise KeyError(f"No connection found between {zone_a} and {zone_b}")

    def mark_in_transit_connections(self):
        for drone in self.drones.values():
            if drone.status == "in_transit":
                key = self.find_connection_key(
                    drone.path[drone.target], drone.path[drone.target + 1])
                self.connection_obj[key].drone_in += 1

    def deliver(self, drone):
        drone.status = "delivered"
        self.delivered_count += 1

    def run(self):
        while self.delivered_count < self.nb_drones:
            move_log = {}
            self.reset_connection_drone()
            self.mark_in_transit_connections()

            for drone in self.drones.values():
                if drone.status == "delivered":
                    continue

                current_zone = self.zones[drone.path[drone.target]]
                next_zone = self.zones[drone.path[drone.target + 1]]
                current_connection = self.find_connection_key(
                    current_zone.name, next_zone.name)

                if drone.status == "in_transit":
                    drone.move()
                    move_log[drone.id_d] = next_zone.name
                    if next_zone.name == self.end_name:
                        self.deliver(drone)
                    else:
                        drone.status = "waiting"
                    continue

                has_zone_capacity = (
                    next_zone.name == self.end_name
                    or next_zone.current_drones < next_zone.max_drones
                )
                has_link_capacity = (
                    self.connection_obj[current_connection].drone_in
                    < self.connection_obj[current_connection].max_link_capacity
                )

                if not (has_zone_capacity and has_link_capacity):
                    continue

                self.connection_obj[current_connection].drone_in += 1

                if next_zone.zone_t == "restricted" and next_zone.name != self.end_name:
                    drone.status = "in_transit"
                    current_zone.current_drones -= 1
                    next_zone.current_drones += 1
                    move_log[drone.id_d] = current_connection
                else:
                    drone.move()
                    current_zone.current_drones -= 1
                    if next_zone.name != self.end_name:
                        next_zone.current_drones += 1
                    move_log[drone.id_d] = next_zone.name
                    if next_zone.name == self.end_name:
                        self.deliver(drone)

            self.current_turn += 1
            self.print_move_log(move_log)

        print(self.current_turn)