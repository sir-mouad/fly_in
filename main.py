import sys
from parse import Parse
from zone import Zone
from drone import Drone
from connection import Connection
from simulation import Simulation
from algo import Algo
from color import Color


if __name__ == "__main__":
    try:
        par = Parse()
        path = par.get_path()
        config = par.parse_config(path)
        hubs = config["hubs"]
        nb_drones = config["nb_drones"]
        connections = config["connections"]
        start_name, end_name = par.check_hubs(config["hubs"], nb_drones)

        zones = {}
        for name, info in hubs.items():
            zones[name] = Zone(info["prefix"], name, info["x"],
                               info["y"], info["attrs"]["color"],
                               info["attrs"]["max_drones"],
                               info["attrs"]["zone"])
        zones[start_name].current_drones = nb_drones

        connection_obj = {}
        for key, info in connections.items():
            connection_obj[key] = Connection(
                info["zone_a"], info["zone_b"],
                info["attrs"]["max_link_capacity"])

        color = Color(zones)

        sim = Simulation(zones, connection_obj, None,
                         nb_drones, start_name, end_name, color)

        algo = Algo(zones, connection_obj, start_name, end_name, sim)
        path_cond = algo.mult_path_find()

        drones = {}
        i = 1
        while i <= nb_drones:
            for path in sim.paths:
                for j in range(path_cond[f"{path}"]['min_capacity']):
                    if i <= nb_drones:
                        drones[i] = Drone(i, start_name, "waiting", path)
                        i += 1

        sim.drones = drones
        sim.run()
        print(f"num_turns: {sim.current_turn}")
    except PermissionError:
        print(f"Error: 'Nice try but I catch that' Permission denied: {path}")
    except FileNotFoundError:
        print("Error: 'Bruuh :(' write path correctly ")
    except Exception as e:
        print(e)
        sys.exit(1)
