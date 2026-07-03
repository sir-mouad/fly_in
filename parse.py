import sys
import re
from color import Color


class Parse:

    def get_path(self) -> str:
        """Return the config file path passed as a command line argument."""
        try:
            path = sys.argv[1]
        except IndexError:
            print("Error: give the path of config")
            sys.exit(1)
        return path

    def check_coordinates(self, hubs: dict, x: str, y: str) -> None:
        for hub in hubs:
            if hubs[hub]["x"] == int(x) and hubs[hub]["y"] == int(y):
                raise ValueError("Error: use the same coordinates "
                                 "of zone in an other zone")

    def parse_config(self, path: str) -> dict:
        """Parse the config file into hubs, connections and nb_drones."""
        hubs: dict = {}
        connections: dict = {}
        nb_drones: int = 0
        supported_zones = ["normal", "blocked", "restricted", "priority"]
        index = 0
        with open(path, "r") as f:
            for line in f:

                if line.startswith("#") or line.strip() == "":
                    continue

                elif line.startswith("nb_drones"):
                    index += 1
                    match = re.fullmatch(r"nb_drones:\s*(\d+)", line.strip())
                    if index != 1:
                        raise ValueError("Error: The first line must define "
                                         "the number of drones using nb_drones"
                                         )
                    if not match:
                        raise ValueError("Error: nb_drones wrong")
                    nb_drones = int(match.group(1))

                elif line.startswith(("start_hub", "hub", "end_hub")):
                    index += 1
                    match = re.fullmatch(
                        r"(\w+):\s+(\w+)\s+(-?\d+)\s+(-?\d+)(?:\s+\[(.*)\])?",
                        line.strip())
                    if not match:
                        raise ValueError(f"something wrong in: {line.strip()}")
                    prefix, name, x, y, attr_str = match.groups()
                    attrs: dict[str, str | int] = {}
                    if attr_str:
                        for token in attr_str.split():
                            match = re.fullmatch(r"(\w+)=(-?\w+)", token)
                            if not match:
                                raise ValueError(f"Invalid attr: {token} "
                                                 f"in <<{line.strip()}")
                            key, value = match.groups()
                            if key in attrs:
                                raise ValueError(f"Error: use {key} twice"
                                                 f" in <<{line.strip()}>>")
                            attrs[key] = value
                    if len(attrs) != 0:
                        j = 0
                        supported_attrs: list[str] = [
                            "color", "zone", "max_drones"]
                        for attr in attrs:
                            if attr in supported_attrs:
                                j += 1
                        if j < len(attrs):
                            raise ValueError("Error: insupported attrs in "
                                             f"<<{line.strip()}>>")
                    if "max_drones" in attrs:
                        try:
                            attrs["max_drones"] = int(attrs["max_drones"])
                        except ValueError:
                            raise ValueError("Error: max_drones must intger "
                                             f"in <<{line.strip()}>>")
                    if "zone" not in attrs:
                        attrs["zone"] = "normal"
                    if "color" not in attrs or attrs["color"] \
                            not in Color.color_rbg:
                        attrs["color"] = "none"
                    if "max_drones" not in attrs:
                        attrs["max_drones"] = 1
                    if attrs["zone"] not in supported_zones:
                        raise ValueError(
                            "Error: use type zone not supported in "
                            f"<<{line.strip()}>>")
                    if int(attrs["max_drones"]) <= 0:
                        raise ValueError("Error: max_drones most positive in:"
                                         f"{line.strip()}")
                    if name in hubs:
                        raise ValueError(
                            "Error: duplicate name of zone in "
                            f"<<{line.strip()}>>")
                    self.check_coordinates(hubs, x, y)
                    hubs[name] = {"prefix": prefix, "x": int(
                        x), "y": int(y), "attrs": attrs}

                elif line.startswith("connection"):
                    index += 1
                    match = re.fullmatch(
                        r"connection:\s*(\w+)-(\w+)(?:\s+\[(.*)\])?",
                        line.strip())
                    if not match:
                        raise ValueError(f"something wrong in: {line.strip()}")
                    zone_a, zone_b, attr_str = match.groups()
                    attrs_con: dict[str, str | int] = {}
                    if attr_str:
                        match = re.fullmatch(
                            r"(max_link_capacity)=(-?\d+)", attr_str)
                        if not match:
                            raise ValueError(f"Invalid attr: {attr_str} "
                                             f"in <<{line.strip()}>>")
                        key, value = match.groups()
                        attrs_con[key] = value
                    if "max_link_capacity" in attrs_con:
                        attrs_con["max_link_capacity"] = int(
                            attrs_con["max_link_capacity"])
                        if int(attrs_con["max_link_capacity"]) <= 0:
                            raise ValueError(
                                "Error: max_link_capacity most positive")
                    if "max_link_capacity" not in attrs_con:
                        attrs_con["max_link_capacity"] = 1
                    if zone_a not in hubs or zone_b not in hubs:
                        raise ValueError(
                            f"zone connection not found in <<{line.strip()}>>")
                    key = "-".join(sorted([zone_a, zone_b]))
                    if key in connections:
                        raise ValueError(
                            "Error: duplicate connections in "
                            f"<<{line.strip()}>>")
                    if zone_a == zone_b:
                        raise ValueError("Error: you use the same zone in "
                                         f"<<{line.strip()}>>")
                    connections[f"{zone_a}-{zone_b}"] = {"zone_a": zone_a,
                                                         "zone_b": zone_b,
                                                         "attrs": attrs_con}

                else:
                    raise ValueError(
                        f"Error: something wrong in <<{line.strip()}>>")
        if not nb_drones:
            raise ValueError("Error: nb_drones not found")
        if not connections:
            raise ValueError("Error: forget connections")
        return {
            "nb_drones": nb_drones,
            "hubs": hubs,
            "connections": connections,
        }

    def check_hubs(self, hubs: dict, nb_drones: int) -> tuple[str, str]:
        """Validate exactly one start and one end hub exist and
            return their names."""
        start_i = 0
        end_i = 0
        start_name = ""
        end_name = ""
        for hub in hubs:
            if hubs[hub]["prefix"] == "start_hub":
                if hubs[hub]["attrs"]["zone"] == "blocked":
                    raise ValueError("Error: impossible config")
                start_name = hub
                start_i += 1
                hubs[hub]["attrs"]["max_drones"] = nb_drones
            if hubs[hub]["prefix"] == "end_hub":
                if hubs[hub]["attrs"]["zone"] == "blocked":
                    raise ValueError("Error: impossible config")
                end_name = hub
                end_i += 1
                hubs[hub]["attrs"]["max_drones"] = nb_drones
        if start_i == 0 or end_i == 0:
            raise ValueError("Error: start or end hubs not find")
        if start_i > 1 or end_i > 1:
            raise ValueError("Error: start or end hubs more that 1")

        return start_name, end_name
