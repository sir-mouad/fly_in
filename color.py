from zone import Zone


class Color:

    def __init__(self, zones: dict[str, Zone]) -> None:
        """Store zones so their names can be printed
            in their assigned color."""
        self.zones = zones

    def pint_zone(self, zone: str) -> str:
        """Return the zone name wrapped in an ANSI color escape code."""
        color_rbg: dict[str, tuple[int, int, int]] = {
            "none":       (255, 255, 255),
            "white":      (255, 255, 255),
            "black":      (0, 0, 0),
            "red":        (255, 0, 0),
            "green":      (0, 255, 0),
            "blue":       (0, 0, 255),
            "yellow":     (255, 255, 0),
            "cyan":       (0, 255, 255),
            "magenta":    (255, 0, 255),
            "orange":     (255, 165, 0),
            "purple":     (128, 0, 128),
            "pink":       (255, 192, 203),
            "brown":      (139, 69, 19),
            "gray":       (128, 128, 128),
            "grey":       (128, 128, 128),
            "lightgray":  (211, 211, 211),
            "darkgray":   (64, 64, 64),
            "maroon":     (128, 0, 0),
            "navy":       (0, 0, 128),
            "olive":      (128, 128, 0),
            "teal":       (0, 128, 128),
            "lime":       (0, 255, 0),
            "indigo":     (75, 0, 130),
            "violet":     (238, 130, 238),
            "gold":       (255, 215, 0),
            "silver":     (192, 192, 192),
            "crimson":    (220, 20, 60),
            "darkred":    (139, 0, 0),
            "darkgreen":  (0, 100, 0),
            "darkblue":   (0, 0, 139),
            "lightblue":  (173, 216, 230),
            "lightgreen": (144, 238, 144),
            "skyblue":    (135, 206, 235),
            "salmon":     (250, 128, 114),
            "coral":      (255, 127, 80),
            "turquoise":  (64, 224, 208),
            "lavender":   (230, 230, 250),
            "beige":      (245, 245, 220),
            "khaki":      (240, 230, 140),
            "chocolate":  (210, 105, 30),
            "tan":        (210, 180, 140),
            "plum":       (221, 160, 221),
            "orchid":     (218, 112, 214),
            "tomato":     (255, 99, 71),
            "peru":       (205, 133, 63),
            "sienna":     (160, 82, 45),
            "azure":      (240, 255, 255),
            "ivory":      (255, 255, 240),
            "mint":       (189, 252, 201),
            "rose":       (255, 0, 127),
            "amber":      (255, 191, 0),
            "charcoal":   (54, 69, 79),
            "rainbow":    (255, 0, 127)}
        r, b, g = color_rbg[self.zones[zone].color]
        return f"\033[38;2;{r};{b};{g}m{zone}\033[0m"
