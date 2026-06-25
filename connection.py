

class Connection:
    def __init__(self, zone_a, zone_b, max_link_capacity, drone_in=0):
        self.zone_a = zone_a
        self.zone_b = zone_b 
        self.max_link_capacity = max_link_capacity
        self.drone_in = drone_in
