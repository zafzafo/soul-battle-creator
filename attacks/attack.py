
import pygame
import math
from assets.graphics import build_surface, create_bone_surface, BLASTER_PIXELS

class Attack:
    def __init__(self, data):
        self.data = data
        self.type = data.get('type', 'base')
        self.start_time = float(data.get('start_time', 0.0))
        self.duration = float(data.get('duration', 3.0))
        self.end_time = self.start_time + self.duration
        self.spin_speed = float(data.get('spin_speed', 0.0)) # degrees per second
        self.active = False
        self.finished = False

    def update(self, dt, current_time, *args, **kwargs):
        if self.start_time <= current_time <= self.end_time:
            self.active = True
        else:
            self.active = False
        if current_time > self.end_time:
            self.finished = True
            
    def draw(self, screen):
        pass
        
    def check_collision(self, soul):
        pass
        
    def to_dict(self):
        return self.data.copy()

class Bone(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.x = float(data.get('x', 200))
        self.y = float(data.get('y', 200))
        self.width = int(data.get('width', 20))
        self.height = int(data.get('height', 100))
        self.speed = float(data.get('speed', 150))
        self.direction = float(data.get('direction', 180)) # travel angle in degrees
        self.angle = float(data.get('angle', self.direction)) # visual and collision orientation in degrees
        self.damage = int(data.get('damage', 5))
        self.track_player = bool(data.get('track_player', False))
        self.has_aimed = False
        self.rect = pygame.Rect(int(self.x), int(self.y), self.width, self.height)
        self.surf = None
        self.rotated_surf = None
        self.rotated_rect = None
        
    def update(self, dt, current_time, soul=None):
        super().update(dt, current_time, soul)
        if self.active:
            if self.track_player and not self.has_aimed and soul is not None:
                # Aim once at player center when attack spawns / activates
                cx = self.x + self.width / 2.0
                cy = self.y + self.height / 2.0
                dx = soul.rect.centerx - cx
                dy = soul.rect.centery - cy
                # In standard math: angle = degrees(atan2(-dy, dx)) % 360
                calc_dir = math.degrees(math.atan2(-dy, dx)) % 360
                self.direction = calc_dir
                self.angle = calc_dir
                self.has_aimed = True

            # Spin rotation
            if self.spin_speed != 0:
                self.angle = (self.angle + self.spin_speed * dt) % 360
            
            # Linear movement
            if self.speed != 0:
                rad = math.radians(self.direction)
                self.x += math.cos(rad) * self.speed * dt
                self.y -= math.sin(rad) * self.speed * dt
                self.rect.x = int(self.x)
                self.rect.y = int(self.y)

    def _get_base_surface(self):
        if not hasattr(self, 'surf') or self.surf is None:
            self.surf = create_bone_surface(self.width, self.height, (255, 255, 255))
        return self.surf

    def _update_rotated_geometry(self):
        base_surf = self._get_base_surface()
        self.rotated_surf = pygame.transform.rotate(base_surf, self.angle - 90)
        self.rotated_rect = self.rotated_surf.get_rect(center=self.rect.center)

    def draw(self, screen):
        self._update_rotated_geometry()
        screen.blit(self.rotated_surf, self.rotated_rect.topleft)
        
    def _is_colliding(self, soul):
        if self.rotated_rect is None or self.rotated_surf is None:
            self._update_rotated_geometry()
            
        hitbox = self.rotated_rect if self.rotated_rect else self.rect
        if not hitbox.colliderect(soul.rect):
            return False
            
        # Exact mask collision
        try:
            bone_mask = pygame.mask.from_surface(self.rotated_surf)
            soul_mask = pygame.mask.Mask((soul.rect.width, soul.rect.height), fill=True)
            offset = (soul.rect.x - hitbox.x, soul.rect.y - hitbox.y)
            return bone_mask.overlap(soul_mask, offset) is not None
        except Exception:
            return True

    def check_collision(self, soul):
        if self._is_colliding(soul):
            soul.take_damage(self.damage)

class BlueBone(Bone):
    def __init__(self, data):
        super().__init__(data)
        self.damage_while_moving = data.get('damage_while_moving', False)

    def _get_base_surface(self):
        if not hasattr(self, 'surf') or self.surf is None:
            self.surf = create_bone_surface(self.width, self.height, (0, 162, 232))
        return self.surf
        
    def check_collision(self, soul):
        if self._is_colliding(soul):
            if self.damage_while_moving or soul.is_moving():
                soul.take_damage(self.damage)

class OrangeBone(Bone):
    def __init__(self, data):
        super().__init__(data)
        self.damage_while_moving = data.get('damage_while_moving', True)

    def _get_base_surface(self):
        if not hasattr(self, 'surf') or self.surf is None:
            self.surf = create_bone_surface(self.width, self.height, (255, 127, 39))
        return self.surf
        
    def check_collision(self, soul):
        if self._is_colliding(soul):
            if not self.damage_while_moving or not soul.is_moving():
                soul.take_damage(self.damage)

class GasterBlaster(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.x = float(data.get('x', 250))
        self.y = float(data.get('y', 50))
        self.head_width = int(data.get('head_width', 60))
        self.head_height = int(data.get('head_height', 80))
        self.direction = float(data.get('direction', 270)) # 270 is down
        self.charge_time = float(data.get('charge_time', 1.0))
        self.blast_duration = float(data.get('blast_duration', 0.5))
        self.damage = int(data.get('damage', 10))
        self.track_player = bool(data.get('track_player', False))
        self.has_aimed = False
        
        self.beam_width = self.head_width
        self.fade_duration = 0.36 # 10 to 12 frames (~0.33 to 0.40 seconds) to fade out
        self.fade_alpha = 1.0
        self.popin_duration = 0.067 # 2 frames (~0.067s) rapid pop-in expansion
        self.popin_scale = 1.0
        self.state = "warning" # warning -> blast -> fade -> done
        self.charge_played = False
        self.blast_played = False
        
    def update(self, dt, current_time, soul=None):
        super().update(dt, current_time, soul)
        if self.active:
            if self.track_player and not self.has_aimed and soul is not None:
                # Aim once at player center when blaster spawns
                dx = soul.rect.centerx - self.x
                dy = soul.rect.centery - self.y
                self.direction = math.degrees(math.atan2(-dy, dx)) % 360
                self.has_aimed = True

            if self.spin_speed != 0:
                self.direction = (self.direction + self.spin_speed * dt) % 360
            elapsed = current_time - self.start_time
            
            # Pop-in scaling during the first 2 frames
            if elapsed < self.popin_duration:
                # Frame 1: compact skull (~45%), Frame 2: rapid expansion (~78%), then 100%
                p = elapsed / max(0.001, self.popin_duration)
                if p < 0.5:
                    self.popin_scale = 0.45
                else:
                    self.popin_scale = 0.78
            else:
                self.popin_scale = 1.0

            if elapsed < self.charge_time:
                self.state = "warning"
                self.fade_alpha = 1.0
                if not self.charge_played:
                    self.charge_played = True
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("gaster_blaster_charge")
                    except Exception:
                        pass
            elif elapsed < self.charge_time + self.blast_duration:
                self.state = "blast"
                self.fade_alpha = 1.0
                self.beam_x = self.x
                self.beam_y = self.y
                if not self.blast_played:
                    self.blast_played = True
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("gaster_blaster_blast")
                    except Exception:
                        pass
            elif elapsed < self.charge_time + self.blast_duration + self.fade_duration:
                if self.state != "fade":
                    self.beam_x = getattr(self, 'beam_x', self.x)
                    self.beam_y = getattr(self, 'beam_y', self.y)
                self.state = "fade"
                fade_elapsed = elapsed - (self.charge_time + self.blast_duration)
                self.fade_alpha = max(0.0, 1.0 - (fade_elapsed / self.fade_duration))
                # Move blaster head backward (opposite direction of blast) without rotating
                rad = math.radians(self.direction)
                recoil_speed = 1600.0
                self.x -= math.cos(rad) * recoil_speed * dt
                self.y += math.sin(rad) * recoil_speed * dt
            else:
                self.state = "done"
                self.fade_alpha = 0.0
        else:
            pass

    def draw(self, screen):
        if self.state in ("warning", "blast", "fade"):
            # 1. Draw Beam UNDER the blaster sprite if blasting or fading out
            if self.state in ("blast", "fade") and self.fade_alpha > 0.01:
                custom_beam = None
                try:
                    from assets.sprite_manager import SpriteManager
                    custom_beam = SpriteManager.get_instance().get_sprite("gaster_blaster_blast")
                except Exception:
                    pass

                rad = math.radians(self.direction)
                bx = getattr(self, 'beam_x', self.x)
                by = getattr(self, 'beam_y', self.y)
                end_x = bx + math.cos(rad) * 1200
                end_y = by - math.sin(rad) * 1200

                alpha_int = int(255 * self.fade_alpha)

                if custom_beam is not None:
                    # Scale custom beam along its length (1200px) and width (beam_width)
                    beam_len = 1200
                    scaled_beam = pygame.transform.scale(custom_beam, (int(self.beam_width), int(beam_len)))
                    rot_beam = pygame.transform.rotate(scaled_beam, self.direction - 270)
                    beam_center_x = bx + math.cos(rad) * (beam_len / 2)
                    beam_center_y = by - math.sin(rad) * (beam_len / 2)
                    beam_rect = rot_beam.get_rect(center=(int(beam_center_x), int(beam_center_y)))
                    
                    if self.fade_alpha < 0.99:
                        beam_to_blit = rot_beam.copy()
                        beam_to_blit.set_alpha(alpha_int)
                        screen.blit(beam_to_blit, beam_rect.topleft)
                    else:
                        screen.blit(rot_beam, beam_rect.topleft)
                else:
                    perp_rad = rad + math.pi/2
                    dx = math.cos(perp_rad) * (self.beam_width / 2)
                    dy = -math.sin(perp_rad) * (self.beam_width / 2)
                    
                    p1 = (bx + dx, by + dy)
                    p2 = (bx - dx, by - dy)
                    p3 = (end_x - dx, end_y - dy)
                    p4 = (end_x + dx, end_y + dy)
                    
                    inner_dx = math.cos(perp_rad) * (self.beam_width / 4)
                    inner_dy = -math.sin(perp_rad) * (self.beam_width / 4)
                    ip1 = (bx + inner_dx, by + inner_dy)
                    ip2 = (bx - inner_dx, by - inner_dy)
                    ip3 = (end_x - inner_dx, end_y - inner_dy)
                    ip4 = (end_x + inner_dx, end_y + inner_dy)
                    
                    if self.fade_alpha < 0.99:
                        # Draw to transparent surface for fading
                        beam_surf = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
                        pygame.draw.polygon(beam_surf, (255, 255, 255, alpha_int), [p1, p2, p3, p4])
                        pygame.draw.polygon(beam_surf, (200, 240, 255, alpha_int), [ip1, ip2, ip3, ip4])
                        screen.blit(beam_surf, (0, 0))
                    else:
                        pygame.draw.polygon(screen, (255, 255, 255), [p1, p2, p3, p4])
                        pygame.draw.polygon(screen, (200, 240, 255), [ip1, ip2, ip3, ip4])

            # 2. Draw Head on top of beam (with pop-in expansion and fade-out transparency)
            cur_w = max(1, int(self.head_width * self.popin_scale))
            cur_h = max(1, int(self.head_height * self.popin_scale))

            custom_key = "gaster_blaster_charge" if self.state == "warning" else "gaster_blaster_attack"
            custom_surf = None
            try:
                from assets.sprite_manager import SpriteManager
                mgr = SpriteManager.get_instance()
                custom_surf = mgr.get_sprite(custom_key)
                if custom_surf is None and self.state in ("blast", "fade"):
                    custom_surf = mgr.get_sprite("gaster_blaster_charge")
            except Exception:
                pass

            if custom_surf is not None:
                head_to_draw = pygame.transform.scale(custom_surf, (cur_w, cur_h))
            else:
                raw_surf = build_surface(BLASTER_PIXELS, 1, color1=(0,0,0), color2=(255,255,255))
                head_to_draw = pygame.transform.scale(raw_surf, (cur_w, cur_h))
            
            rotated = pygame.transform.rotate(head_to_draw, self.direction - 270)
            rect = rotated.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(rotated, rect.topleft)

    def check_collision(self, soul):
        # Damage active during blast and the initial portion of the fadeout
        if self.state == "blast" or (self.state == "fade" and self.fade_alpha > 0.4):
            rad = math.radians(self.direction)
            perp_rad = rad + math.pi/2
            
            bx = getattr(self, 'beam_x', self.x)
            by = getattr(self, 'beam_y', self.y)
            vx = soul.rect.centerx - bx
            vy = soul.rect.centery - by
            
            dx = math.cos(rad)
            dy = -math.sin(rad)
            
            proj = vx * dx + vy * dy
            
            if proj > 0:
                px = math.cos(perp_rad)
                py = -math.sin(perp_rad)
                
                dist = abs(vx * px + vy * py)
                
                if dist < (self.beam_width / 2) + 8:
                    soul.take_damage(self.damage)

class GravityChange(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.gravity_dir = data.get('gravity_dir', 'DOWN')
        self.applied = False
        
    def update(self, dt, current_time, *args, **kwargs):
        super().update(dt, current_time, *args, **kwargs)
        
    def draw(self, screen):
        pass
        
    def check_collision(self, soul):
        if self.active and not self.applied:
            soul.gravity_dir = self.gravity_dir
            soul.color = "blue"
            self.applied = True

class RemoveGravity(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.applied = False
        
    def update(self, dt, current_time, *args, **kwargs):
        super().update(dt, current_time, *args, **kwargs)
        
    def draw(self, screen):
        pass
        
    def check_collision(self, soul):
        if self.active and not self.applied:
            soul.color = "red"
            soul.gravity_dir = "DOWN"
            self.applied = True

class Platform(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.x = float(data.get('x', 640))
        self.y = float(data.get('y', 350))
        self.width = int(data.get('width', 100))
        self.height = int(data.get('height', 16))
        self.speed = float(data.get('speed', 100))
        self.direction = float(data.get('direction', 180)) # 180 is left, 0 is right, 90 is up, 270 is down
        self.rect = pygame.Rect(int(self.x - self.width // 2), int(self.y - self.height // 2), self.width, self.height)
        self.dx = 0.0
        self.dy = 0.0

    def update(self, dt, current_time, *args, **kwargs):
        super().update(dt, current_time, *args, **kwargs)
        if self.active:
            if self.speed != 0:
                rad = math.radians(self.direction)
                self.dx = math.cos(rad) * self.speed * dt
                self.dy = -math.sin(rad) * self.speed * dt
                self.x += self.dx
                self.y += self.dy
                self.rect.center = (int(self.x), int(self.y))
            else:
                self.dx = 0.0
                self.dy = 0.0

    def draw(self, screen):
        r = self.rect
        # Base Undertale green platform body
        pygame.draw.rect(screen, (0, 180, 40), r, border_radius=3)
        # Top ledge highlight
        pygame.draw.line(screen, (100, 255, 120), (r.left + 2, r.top + 2), (r.right - 2, r.top + 2), 2)
        # Border
        pygame.draw.rect(screen, (0, 230, 60), r, width=2, border_radius=3)
        # Vertical hatch marks
        if r.width >= 20:
            for nx in range(r.left + 15, r.right - 10, 20):
                pygame.draw.line(screen, (0, 120, 20), (nx, r.top + 4), (nx, r.bottom - 4), 2)

    def check_collision(self, soul):
        pass

class CameraRotation(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.angle = float(data.get('angle', 90)) # 0, 90, 180, -90 / 270
        self.applied = False
        
    def update(self, dt, current_time, *args, **kwargs):
        super().update(dt, current_time, *args, **kwargs)
        
    def draw(self, screen):
        pass
        
    def check_collision(self, soul):
        pass

class SlamAttack(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.slam_dir = data.get('slam_dir', 'DOWN')
        self.speed = float(data.get('speed', 1400))
        self.damage = int(data.get('damage', 1))
        self.applied = False
        
    def update(self, dt, current_time, *args, **kwargs):
        super().update(dt, current_time, *args, **kwargs)
        
    def draw(self, screen):
        pass
        
    def check_collision(self, soul):
        if self.active and not self.applied:
            soul.slam(self.slam_dir, self.speed, self.damage)
            self.applied = True

class BonePassage(Attack):
    """
    A moving wall of vertical bones with carved-out safe openings.
    The player can safely traverse through the carved passages.
    """
    def __init__(self, data):
        super().__init__(data)
        self.x = float(data.get('x', 700))
        self.y = float(data.get('y', 285)) # vertical center of wall
        self.speed = float(data.get('speed', 160))
        self.direction = float(data.get('direction', 180)) # movement direction
        self.angle = float(data.get('angle', 0)) # orientation rotation
        self.damage = int(data.get('damage', 5))
        self.wall_height = int(data.get('height', 300))
        self.bone_width = int(data.get('bone_width', 14))
        self.bone_spacing = int(data.get('bone_spacing', 16))
        self.column_count = int(data.get('column_count', 32))
        
        # columns: list of dicts: {"top_len": float, "bot_len": float}
        raw_cols = data.get('columns')
        if not raw_cols or len(raw_cols) != self.column_count:
            self.columns = []
            half_h = self.wall_height // 2
            gap = 50
            for i in range(self.column_count):
                self.columns.append({
                    "top_len": max(0, half_h - gap // 2),
                    "bot_len": max(0, half_h - gap // 2)
                })
        else:
            self.columns = [dict(c) for c in raw_cols]
            
        self.cached_surf = None
        self.cached_angle = None

    def update(self, dt, current_time, soul=None):
        super().update(dt, current_time, soul)
        if self.active and self.speed != 0:
            rad = math.radians(self.direction)
            self.x += math.cos(rad) * self.speed * dt
            self.y -= math.sin(rad) * self.speed * dt

    def get_column_rects(self):
        """
        Calculates worldwide bounding rects for unrotated top and bottom bones.
        Returns list of pygame.Rect obstacles.
        """
        rects = []
        bw = self.bone_width
        start_x = self.x - (self.column_count * self.bone_spacing) // 2
        top_y = self.y - self.wall_height // 2
        bot_y = self.y + self.wall_height // 2
        
        for i, col in enumerate(self.columns):
            cx = start_x + i * self.bone_spacing
            top_len = int(col.get('top_len', 0))
            bot_len = int(col.get('bot_len', 0))
            
            if top_len > 4:
                rects.append(pygame.Rect(cx - bw // 2, top_y, bw, top_len))
            if bot_len > 4:
                rects.append(pygame.Rect(cx - bw // 2, bot_y - bot_len, bw, bot_len))
        return rects

    def draw(self, screen):
        if not self.active and getattr(self, 'in_editor', False) is False:
            return
            
        bw = self.bone_width
        start_x = self.x - (self.column_count * self.bone_spacing) // 2
        top_y = self.y - self.wall_height // 2
        bot_y = self.y + self.wall_height // 2
        
        # Draw each column's top and bottom bone segments
        for i, col in enumerate(self.columns):
            cx = int(start_x + i * self.bone_spacing)
            top_len = int(col.get('top_len', 0))
            bot_len = int(col.get('bot_len', 0))
            
            if top_len > 4:
                top_surf = create_bone_surface(bw, top_len, (255, 255, 255))
                screen.blit(top_surf, (cx - bw // 2, int(top_y)))
                
            if bot_len > 4:
                bot_surf = create_bone_surface(bw, bot_len, (255, 255, 255))
                screen.blit(bot_surf, (cx - bw // 2, int(bot_y - bot_len)))

    def check_collision(self, soul):
        if not self.active:
            return
        soul_rect = soul.rect
        for r in self.get_column_rects():
            if r.colliderect(soul_rect):
                soul.take_damage(self.damage)
                break

def create_attack(data):
    t = data.get('type', 'bone')
    if t == 'bone': return Bone(data)
    elif t == 'blue_bone': return BlueBone(data)
    elif t == 'orange_bone': return OrangeBone(data)
    elif t == 'gaster_blaster': return GasterBlaster(data)
    elif t == 'gravity': return GravityChange(data)
    elif t == 'remove_gravity': return RemoveGravity(data)
    elif t == 'platform': return Platform(data)
    elif t == 'camera_rotation': return CameraRotation(data)
    elif t == 'slam': return SlamAttack(data)
    elif t == 'bone_passage': return BonePassage(data)
    return Attack(data)


