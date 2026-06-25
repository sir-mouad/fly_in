

class Simulation:
    def __init__(self, zones, connection_obj, drones, nb_drones, start_name, end_name, paths=[], current_turn=0, delivered_count=0):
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
        i = 1
        for id_d, next_zone in move_log.items():
            if i < len(move_log):
                print(f"D{id_d}-{next_zone} ", end="")
                i += 1
            else:
                print(f"D{id_d}-{next_zone}")

    def run(self):
        while self.delivered_count < self.nb_drones:
            move_log = {}

            for drone in self.drones.values():
                if drone.current_position == self.end_name and drone.status == "waiting":
                    drone.status = "delivered"
                    privious_connection = f"{drone.path[drone.target - 1]}-{drone.path[drone.target]}"
                    self.connection_obj[privious_connection].drone_in -= 1
                    self.delivered_count += 1
                    continue

                if drone.status == "waiting" or drone.status == "in_transit":
                    if drone.current_position is not drone.path[0] and drone.status is not "in_transit":
                        privious_connection = f"{drone.path[drone.target - 1]}-{drone.path[drone.target]}"
                        self.connection_obj[privious_connection].drone_in -= 1
                    current_zone = self.zones[drone.path[drone.target]]
                    next_zone = self.zones[drone.path[drone.target + 1]]
                    current_connection = f"{drone.path[drone.target]}-{drone.path[drone.target + 1]}"
                    if drone.status == "in_transit":
                        drone.move()
                        self.connection_obj[current_connection].drone_in += 1
                        drone.status = "waiting"
                        move_log[drone.id_d] = next_zone.name
                        continue
                    if (next_zone.name == self.end_name or next_zone.current_drones < next_zone.max_drones) and self.connection_obj[current_connection].drone_in < self.connection_obj[current_connection].max_link_capacity:
                        if next_zone.zone_t == "restricted":
                            drone.status = "in_transit"
                            next_zone.current_drones += 1
                            current_zone.current_drones -= 1
                            self.connection_obj[current_connection].drone_in += 1
                            move_log[drone.id_d] = f"{current_zone.name}-{next_zone.name}"
                        else:
                            drone.move()
                            next_zone.current_drones += 1
                            self.connection_obj[current_connection].drone_in += 1
                            current_zone.current_drones -= 1
                            move_log[drone.id_d] = next_zone.name

            self.current_turn += 1
            self.print_move_log(move_log)
        print(self.current_turn)
