

class Drone:

    def __init__(self, id_d, current_position, status, path=[],
                 target=0, turns_remaining=0):

        self.id_d = id_d
        self.current_position = current_position
        self.status = status
        self.path = path
        self.target = target
        self.turns_remaining = turns_remaining

    def move(self):
        self.target += 1
        self.current_position = self.path[self.target]
