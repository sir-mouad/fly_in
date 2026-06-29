class Zone:
    def __init__(self, prefix: str, name: str, x: int, y: int, color: str,
                 max_drones: int, zone_t: str) -> None:
        """Zone with position, color, type and drone capacity tracking."""
        self.prefix = prefix
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.max_drones = max_drones
        self.zone_t = zone_t
        self. current_drones = 0
