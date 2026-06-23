

class Simulation:
    # attribute :  , turn_log
    def __init__(self, zones, connection_obj, drones, nb_drones, start_name, end_name, current_turn, delivered_count):
        self.zones = zones
        self.connection_obj = connection_obj
        self.drones = drones
        self.nb_drones = nb_drones
        self.start_name = start_name
        self.end_name = end_name
        self.current_turn = current_turn
        self.delivered_count = delivered_count
        # self.turn_log = turn_log

    def print_move_log(self, move_log):
        i = 1
        for id_d, next_zone in move_log.items():
            if i < len(move_log):
                print(f"D{id_d}-{next_zone} ", end="")
                i += 1
            else:
                print(f"D{id_d}-{next_zone}")

    def run(self, path):
        while self.delivered_count < self.nb_drones:
            move_log = {}

            for drone in self.drones.values():
                if drone.current_position == self.end_name and drone.status == "waiting":
                    drone.status = "delivered"
                    self.delivered_count += 1

                if drone.status == "waiting" or drone.status == "in_transit":
                    current_zone = self.zones[path[drone.target]]
                    next_zone = self.zones[path[drone.target + 1]]
                    if drone.status == "in_transit":
                        drone.move()
                        drone.status = "waiting"
                        move_log[drone.id] = next_zone.name
                        continue

                    if next_zone.max_drones > next_zone.current_drones or next_zone.name == self.end_name:
                        if next_zone.zone_t == "restricted":
                            drone.status = "in_transit"
                            next_zone.current_drones += 1
                            current_zone.current_drones -= 1
                            move_log[drone.id] = f"{current_zone.name}-{next_zone.name}"
                        else:
                            drone.move()
                            next_zone.current_drones += 1
                            current_zone.current_drones -= 1
                            move_log[drone.id] = next_zone.name

            self.current_turn += 1
            self.print_move_log(move_log)
