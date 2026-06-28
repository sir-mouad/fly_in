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
        self.turn_log = []

    # def print_move_log(self, move_log):
    #     print(" ".join(f"D{id_d}-{zone}" for id_d, zone in move_log.items()))
    def color_zone(self, zone):
        color_rgb = {
            "black":      (0, 0, 0),
            "none": (255, 255, 255),
            "white":      (255, 255, 255),
            "red":        (255, 0, 0),
            "green":      (0, 255, 0),
            "blue":       (0, 0, 255),
            "yellow":     (255, 255, 0),
            "cyan":       (0, 255, 255),
            "magenta":    (255, 0, 255),
            "orange":     (255, 165, 0),
            "purple":     (128, 0, 128),
            "pink":       (255, 192, 203),
            "brown":      (139, 69, 19),
            "gray":       (128, 128, 128),
            "grey":       (128, 128, 128),
            "lightgray":  (211, 211, 211),
            "darkgray":   (64, 64, 64),
            "maroon":     (128, 0, 0),
            "navy":       (0, 0, 128),
            "olive":      (128, 128, 0),
            "teal":       (0, 128, 128),
            "lime":       (0, 255, 0),
            "indigo":     (75, 0, 130),
            "violet":     (238, 130, 238),
            "gold":       (255, 215, 0),
            "silver":     (192, 192, 192),
            "crimson":    (220, 20, 60),
            "darkred":    (139, 0, 0),
            "darkgreen":  (0, 100, 0),
            "darkblue":   (0, 0, 139),
            "lightblue":  (173, 216, 230),
            "lightgreen": (144, 238, 144),
            "skyblue":    (135, 206, 235),
            "salmon":     (250, 128, 114),
            "coral":      (255, 127, 80),
            "turquoise":  (64, 224, 208),
            "lavender":   (230, 230, 250),
            "beige":      (245, 245, 220),
            "khaki":      (240, 230, 140),
            "chocolate":  (210, 105, 30),
            "tan":        (210, 180, 140),
            "plum":       (221, 160, 221),
            "orchid":     (218, 112, 214),
            "tomato":     (255, 99, 71),
            "peru":       (205, 133, 63),
            "sienna":     (160, 82, 45),
            "azure":      (240, 255, 255),
            "ivory":      (255, 255, 240),
            "mint":       (189, 252, 201),
            "rose":       (255, 0, 127),
            "amber":      (255, 191, 0),
            "charcoal":   (54, 69, 79),
            "rainbow":    (255, 0, 127),
        }
        r, b, g = color_rgb[self.zones[zone].color]
        return f"\033[38;2;{r};{b};{g}m{zone}\033[0m"

    def print_move_log(self, move_log):
        log = ""
        for id_d, zone in move_log.items():
            if "-" in zone:
                zone_a = self.connection_obj[zone].zone_a
                zone_b = self.connection_obj[zone].zone_b
                color_a = self.color_zone(zone_a)
                color_b = self.color_zone(zone_b)
                log += f"D{id_d}-{color_a}-{color_b} "
            else:
                color = self.color_zone(zone)
                log += f"D{id_d}-{color} "
        print(log)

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
            self.turn_log.append(move_log)

        print(self.current_turn)
