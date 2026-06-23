

class Drone:

    def __init__(self, id, current_position, status, path, target, turns_remaining):
        self.id = id
        self.current_position = current_position
        self.status = status
        self.path = path
        self.target = target
        self.turns_remaining = turns_remaining

    

    def move(self):
        self.target += 1
        self.current_position = self.path[self.target]

