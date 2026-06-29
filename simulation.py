from zone import Zone
from connection import Connection
from drone import Drone
from color import Color


class Simulation:
    def __init__(self, zones: dict[str, Zone],
                 connection_obj: dict[str, Connection],
                 drones: dict[int, Drone] | None, nb_drones: int,
                 start_name: str, end_name: str, color: Color) -> None:
        """Turn-based engine moving drones from start zone to end zone."""
        self.zones = zones
        self.connection_obj = connection_obj
        self.drones = drones
        self.nb_drones = nb_drones
        self.start_name = start_name
        self.end_name = end_name
        self.color = color
        self.paths: list = []
        self.current_turn: int = 0
        self.delivered_count: int = 0
        self.turn_log: list = []

    def print_move_log(self, move_log: dict[int, str]) -> None:
        """Print one turn's drone movements, colored by destination zone."""
        log: str = ""
        for id_d, zone in move_log.items():
            if "-" in zone:
                zone_a: str = self.connection_obj[zone].zone_a
                zone_b: str = self.connection_obj[zone].zone_b
                color_a: str = self.color.pint_zone(zone_a)
                color_b: str = self.color.pint_zone(zone_b)
                log += f"D{id_d}-{color_a}-{color_b} "
            else:
                color: str = self.color.pint_zone(zone)
                log += f"D{id_d}-{color} "
        print(log)

    def reset_connection_drone(self) -> None:
        """Reset the in-transit drone count on every connection."""
        for conn in self.connection_obj.values():
            conn.drone_in = 0

    def find_connection_key(self, zone_a: str, zone_b: str) -> str:
        """Return the connection key linking two zones, in either order."""
        if f"{zone_a}-{zone_b}" in self.connection_obj:
            return f"{zone_a}-{zone_b}"
        if f"{zone_b}-{zone_a}" in self.connection_obj:
            return f"{zone_b}-{zone_a}"
        raise KeyError(f"No connection found between {zone_a} and {zone_b}")

    def mark_in_transit_connections(self) -> None:
        """Mark connections used by drones in transit to restricted zones."""
        assert self.drones is not None
        for drone in self.drones.values():
            if drone.status == "in_transit":
                key = self.find_connection_key(
                    drone.path[drone.target], drone.path[drone.target + 1])
                self.connection_obj[key].drone_in += 1

    def deliver(self, drone: Drone) -> None:
        """Mark a drone as delivered and increment the delivered counter."""
        drone.status = "delivered"
        self.delivered_count += 1

    def run(self) -> None:
        """Run the turn-by-turn simulation until every drone is delivered."""
        assert self.drones is not None
        while self.delivered_count < self.nb_drones:
            move_log: dict = {}
            self.reset_connection_drone()
            self.mark_in_transit_connections()

            for drone in self.drones.values():
                if drone.status == "delivered":
                    continue

                current_zone: Zone = self.zones[drone.path[drone.target]]
                next_zone: Zone = self.zones[drone.path[drone.target + 1]]
                current_connection: str = self.find_connection_key(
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
                    < self.connection_obj[current_connection].link_capacity
                )

                if not (has_zone_capacity and has_link_capacity):
                    continue

                self.connection_obj[current_connection].drone_in += 1

                if next_zone.zone_t == "restricted" and \
                        next_zone.name != self.end_name:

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

        print(f"num_turns: {self.current_turn}")
