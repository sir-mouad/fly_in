class Drone:

    def __init__(self, id_d: int, current_position: str, status: str,
                 path: list[str] = [], target: int = 0,
                 turns_remaining: int = 0) -> None:
        """Drone with an id, position, status,
            route and progress on that route."""
        self.id_d = id_d
        self.current_position = current_position
        self.status = status
        self.path = path
        self.target = target
        self.turns_remaining = turns_remaining

    def move(self) -> None:
        """Advance the drone to the next zone in its path."""
        self.target += 1
        self.current_position = self.path[self.target]
