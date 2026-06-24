import sys
from parse import Parse
from zone import Zone
from drone import Drone
from connection import Connection
from simulation import Simulation
from algo import Algo


if __name__ == "__main__":
    # try:
    par = Parse()
    path = par.get_path()
    config = par.parse_config(path)
    start_name, end_name = par.check_hubs(config["hubs"])
    hubs = config["hubs"]
    nb_drones = config["nb_drones"]
    connections = config["connections"]
    zones = {}
    for name, info in hubs.items():
        zones[name] = Zone(info["prefix"], name, info["x"], info["y"],
                           info["attrs"]["color"], info["attrs"]["max_drones"], info["attrs"]["zone"], 0)
    connection_obj = {}
    for key, info in connections.items():
        connection_obj[key] = Connection(
            info["zone_a"], info["zone_b"], info["attrs"]["max_link_capacity"], )
    algo = Algo(zones, connection_obj, start_name, end_name)
    previous = algo.run()
    path = algo.path_finder(previous)
    # algo.find_multiple_path()
    drones = {}
    for i in range(1, nb_drones + 1):
        drones[i] = Drone(i, start_name, "waiting", path, 0, 0)
    sim = Simulation(zones, connection_obj, drones,
                     nb_drones, start_name, end_name, 0, 0)
    sim.run(path)
    print(sim.current_turn)
# # except Exception as e:
    #     print(e)
    #     sys.exit(1)
