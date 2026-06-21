import sys
from parse import Parse
from zone import Zone
from drone import Drone
from connection import Connection


if __name__ == "__main__":
    par = Parse()
    try:
        path = par.get_path()
        config = par.parse_config(path)
        start_name, end_name = par.check_hubs(config["hubs"])
    except Exception as e:
        print(e)
        sys.exit(1)
    hubs = config["hubs"]
    nb_drones = config["nb_drones"]
    connections = config["connections"]
    zones = {}
    for name, info in hubs.items():
        if info["prefix"] == "start_hub":
            zones["name"] = Zone(info["prefix"], name, info["x"], info["y"],
                                 info["attrs"]["color"], info["attrs"]["max_drones"], info["attrs"]["zone"], 0, 0)
        else:
            zones["name"] = Zone(info["prefix"], name, info["x"], info["y"],
                                 info["attrs"]["color"], info["attrs"]["max_drones"], info["attrs"]["zone"], 0, float("inf"))

    drones = {}
    for i in range(1, nb_drones + 1):
        drones[i] = Drone(i, start_name, "waiting", [], None, 0)
    connection_obj = {}
    for key, info in connections.items():
        connection_obj[key] = Connection(
            info["zone_a"], info["zone_b"], info["attrs"]["max_link_capacity"], )
