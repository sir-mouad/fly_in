class Connection:
    def __init__(self, zone_a: str, zone_b: str,
                 link_capacity: int) -> None:
        """Link between two zones with a max capacity and
            current drone count."""
        self.zone_a = zone_a
        self.zone_b = zone_b
        self.link_capacity = link_capacity
        self.drone_in = 0
