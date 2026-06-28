import pygame

CELL = 100
ZONE_R = 20
DRONE_R = 6
COLOR_MAP = {
    "red": (220, 60, 60),
    "blue": (60, 100, 220),
    "green": (60, 180, 90),
    "yellow": (230, 210, 60),
    "orange": (230, 150, 50),
    "gray": (130, 130, 130),
    "none": (160, 160, 160),
}


class Visualizer:
    def __init__(self, zones, connection_obj, drones, turn_log):
        self.zones = zones
        self.connection_obj = connection_obj
        self.drones = drones
        self.turn_log = turn_log

        pygame.init()
        self.screen = pygame.display.set_mode((1900, 1200))
        pygame.display.set_caption("Fly-in")
        self.font = pygame.font.SysFont("consolas", 14, bold=True)
        self.small_font = pygame.font.SysFont("consolas", 12)
        self.clock = pygame.time.Clock()

        self.offset_x = 100
        self.offset_y = 300
        self.turn = 0
        self.positions = {d.id_d: d.path[0] for d in self.drones.values()}
        self.dragging = False
        self.drag_start = (0, 0)

    def zone_pos(self, zone):
        return (self.offset_x + zone.x * CELL, self.offset_y + zone.y * CELL)

    def conn_mid_pos(self, key):
        a_name, b_name = key.split("-")
        ax, ay = self.zone_pos(self.zones[a_name])
        bx, by = self.zone_pos(self.zones[b_name])
        return ((ax + bx) // 2, (ay + by) // 2)

    def get_color(self, color_name):
        return COLOR_MAP.get(color_name, (160, 160, 160))

    def draw_text_with_bg(self, text, pos, font,
                          fg=(255, 255, 255), bg=(20, 20, 20)):
        label = font.render(text, True, fg)
        rect = label.get_rect(center=pos)
        bg_rect = rect.inflate(6, 4)
        pygame.draw.rect(self.screen, bg, bg_rect, border_radius=3)
        self.screen.blit(label, rect)

    def draw_zones(self):
        for conn in self.connection_obj.values():
            a = self.zones[conn.zone_a]
            b = self.zones[conn.zone_b]
            pygame.draw.line(self.screen, (120, 120, 120),
                             self.zone_pos(a), self.zone_pos(b), 2)

        for zone in self.zones.values():
            pos = self.zone_pos(zone)
            color = self.get_color(zone.color)
            pygame.draw.circle(self.screen, color, pos, ZONE_R)
            pygame.draw.circle(self.screen, (255, 255, 255), pos, ZONE_R, 1)

            # name ABOVE the zone, with background for contrast
            name_pos = (pos[0], pos[1] - ZONE_R - 12)
            self.draw_text_with_bg(zone.name, name_pos, self.font)

    def draw_drones(self):
        # group drones by where they currently are, so multiple drones
        # stack below the zone instead of overlapping
        grouped = {}
        for d_id, where in self.positions.items():
            grouped.setdefault(where, []).append(d_id)

        for where, d_ids in grouped.items():
            if where in self.zones:
                x, y = self.zone_pos(self.zones[where])
            else:
                x, y = self.conn_mid_pos(where)

            base_y = y + ZONE_R + 14  # start just south of the zone
            for i, d_id in enumerate(d_ids):
                self.draw_text_with_bg(
                    f"D{d_id}", (x, base_y + i * 16),
                    self.small_font, fg=(0, 0, 0), bg=(255, 255, 0))

    def advance_turn(self):
        if self.turn >= len(self.turn_log):
            return
        for d_id, dest in self.turn_log[self.turn].items():
            self.positions[d_id] = dest
        self.turn += 1

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.advance_turn()
                    elif event.key == pygame.K_RIGHT:
                        self.offset_x += 20
                    elif event.key == pygame.K_LEFT:
                        self.offset_x -= 20
                    elif event.key == pygame.K_UP:
                        self.offset_y -= 20
                    elif event.key == pygame.K_DOWN:
                        self.offset_y += 20

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.dragging = True
                    self.drag_start = event.pos
                elif event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = False
                elif event.type == pygame.MOUSEMOTION and self.dragging:
                    dx = event.pos[0] - self.drag_start[0]
                    dy = event.pos[1] - self.drag_start[1]
                    self.offset_x += dx
                    self.offset_y += dy
                    self.drag_start = event.pos

            self.screen.fill((30, 30, 30))
            self.draw_zones()
            self.draw_drones()

            label = self.font.render(
                f"Turn: {self.turn}/{len(self.turn_log)}  (SPACE=next, arrows"
                "/drag=pan)",
                True, (255, 255, 255))
            self.screen.blit(label, (10, 10))

            pygame.display.flip()
            self.clock.tick(30)

        pygame.quit()
