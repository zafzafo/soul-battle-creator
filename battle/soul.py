
import pygame

class Soul:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 16, 16)
        self.color = "red"
        self.speed = 200
        self.hp = 92
        self.max_hp = 92
        
        self.velocity_x = 0
        self.velocity_y = 0
        self.gravity = 1000
        self.jump_strength = -200
        self.jump_timer = 0.0
        self.max_jump_time = 0.65
        self.is_jumping = False
        self.gravity_dir = "DOWN"
        
        self.invincibility_timer = 0.0 # damage tick timer (1/30s = 30 dmg/sec)
        self.is_moving_flag = False
        
        self.is_slamming = False
        self.slam_target_dir = None
        self.slam_damage = 0
        self.just_slammed_wall = False
        
    def slam(self, slam_dir, speed=1400, damage=1):
        self.color = "blue"
        self.gravity_dir = slam_dir
        self.is_slamming = True
        self.slam_target_dir = slam_dir
        self.slam_damage = damage
        
        if slam_dir == "DOWN":
            self.velocity_y = float(speed)
            self.velocity_x = 0
        elif slam_dir == "UP":
            self.velocity_y = -float(speed)
            self.velocity_x = 0
        elif slam_dir == "LEFT":
            self.velocity_x = -float(speed)
            self.velocity_y = 0
        elif slam_dir == "RIGHT":
            self.velocity_x = float(speed)
            self.velocity_y = 0
            
    def is_moving(self):
        return self.is_moving_flag
        
    def take_damage(self, amount=1):
        # Continuous damage without invincibility frames (30 dmg per second = 1 dmg per 0.03333333333s while touching an attack)
        if self.invincibility_timer <= 0:
            self.hp -= 1
            self.invincibility_timer = 1.0 / 30.0 # ~0.03333333333s tick rate
            if self.hp < 0: self.hp = 0
            try:
                from assets.audio_manager import AudioManager
                AudioManager.get_instance().play_sfx("player_hurt")
            except Exception:
                pass

        
    def update(self, dt, keys, battle_box, platforms=None):
        if platforms is None:
            platforms = []
            
        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt
            
        dx, dy = 0, 0
        self.is_moving_flag = False
        prev_rect = self.rect.copy()
        jumped = False
        on_ground = False

        if self.color == "red":
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= self.speed * dt
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += self.speed * dt
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= self.speed * dt
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += self.speed * dt
                
            self.rect.x += dx
            self.rect.y += dy
            
            # Platform collision for red soul (stand on platform)
            for plat in platforms:
                if self.rect.right > plat.rect.left + 2 and self.rect.left < plat.rect.right - 2:
                    if prev_rect.bottom <= plat.rect.top + 10 and self.rect.bottom >= plat.rect.top:
                        self.rect.bottom = plat.rect.top
                        self.rect.x += plat.dx
                        self.rect.y += plat.dy
                        
        elif self.color == "blue":
            if self.gravity_dir == "DOWN":
                if keys[pygame.K_LEFT] or keys[pygame.K_a]: dx -= self.speed * dt
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += self.speed * dt
                
                # Check on ground before moving
                if self.rect.bottom >= battle_box.bottom - 4:
                    on_ground = True
                for plat in platforms:
                    if self.rect.right > plat.rect.left + 2 and self.rect.left < plat.rect.right - 2:
                        if prev_rect.bottom <= plat.rect.top + 12 and self.rect.bottom >= plat.rect.top and self.velocity_y >= 0:
                            on_ground = True
                            break

                holding_jump = bool(keys[pygame.K_UP] or keys[pygame.K_w])
                if holding_jump:
                    if on_ground and not self.is_jumping:
                        self.is_jumping = True
                        self.jump_timer = 0.0
                        self.velocity_y = self.jump_strength
                        jumped = True
                    elif self.is_jumping and self.jump_timer < self.max_jump_time:
                        self.jump_timer += dt
                        self.velocity_y = self.jump_strength
                    else:
                        self.is_jumping = False
                        self.velocity_y += self.gravity * dt
                else:
                    self.is_jumping = False
                    self.velocity_y += self.gravity * dt

                dy = self.velocity_y * dt
                self.rect.x += dx
                self.rect.y += dy
                
                if self.rect.bottom >= battle_box.bottom - 4:
                    self.rect.bottom = battle_box.bottom - 4
                    self.velocity_y = 0
                    self.is_jumping = False
                    on_ground = True
                    
                for plat in platforms:
                    if self.rect.right > plat.rect.left + 2 and self.rect.left < plat.rect.right - 2:
                        if prev_rect.bottom <= plat.rect.top + 12 and self.rect.bottom >= plat.rect.top and self.velocity_y >= 0:
                            self.rect.bottom = plat.rect.top
                            self.velocity_y = 0
                            self.is_jumping = False
                            on_ground = True
                            self.rect.x += plat.dx
                            self.rect.y += plat.dy
                            break
                    
            elif self.gravity_dir == "UP":
                if keys[pygame.K_LEFT] or keys[pygame.K_a]: dx -= self.speed * dt
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += self.speed * dt
                
                if self.rect.top <= battle_box.top + 4:
                    on_ground = True
                for plat in platforms:
                    if self.rect.right > plat.rect.left + 2 and self.rect.left < plat.rect.right - 2:
                        if prev_rect.top >= plat.rect.bottom - 12 and self.rect.top <= plat.rect.bottom and self.velocity_y <= 0:
                            on_ground = True
                            break

                holding_jump = bool(keys[pygame.K_DOWN] or keys[pygame.K_s])
                if holding_jump:
                    if on_ground and not self.is_jumping:
                        self.is_jumping = True
                        self.jump_timer = 0.0
                        self.velocity_y = -self.jump_strength
                        jumped = True
                    elif self.is_jumping and self.jump_timer < self.max_jump_time:
                        self.jump_timer += dt
                        self.velocity_y = -self.jump_strength
                    else:
                        self.is_jumping = False
                        self.velocity_y -= self.gravity * dt
                else:
                    self.is_jumping = False
                    self.velocity_y -= self.gravity * dt

                dy = self.velocity_y * dt
                self.rect.x += dx
                self.rect.y += dy
                
                if self.rect.top <= battle_box.top + 4:
                    self.rect.top = battle_box.top + 4
                    self.velocity_y = 0
                    self.is_jumping = False
                    on_ground = True
                    
                for plat in platforms:
                    if self.rect.right > plat.rect.left + 2 and self.rect.left < plat.rect.right - 2:
                        if prev_rect.top >= plat.rect.bottom - 12 and self.rect.top <= plat.rect.bottom and self.velocity_y <= 0:
                            self.rect.top = plat.rect.bottom
                            self.velocity_y = 0
                            self.is_jumping = False
                            on_ground = True
                            self.rect.x += plat.dx
                            self.rect.y += plat.dy
                            break
                    
            elif self.gravity_dir == "LEFT":
                if keys[pygame.K_UP] or keys[pygame.K_w]: dy -= self.speed * dt
                if keys[pygame.K_DOWN] or keys[pygame.K_s]: dy += self.speed * dt
                
                if self.rect.left <= battle_box.left + 4:
                    on_ground = True
                for plat in platforms:
                    if self.rect.bottom > plat.rect.top + 2 and self.rect.top < plat.rect.bottom - 2:
                        if prev_rect.left >= plat.rect.right - 12 and self.rect.left <= plat.rect.right and self.velocity_x <= 0:
                            on_ground = True
                            break

                holding_jump = bool(keys[pygame.K_RIGHT] or keys[pygame.K_d])
                if holding_jump:
                    if on_ground and not self.is_jumping:
                        self.is_jumping = True
                        self.jump_timer = 0.0
                        self.velocity_x = -self.jump_strength
                        jumped = True
                    elif self.is_jumping and self.jump_timer < self.max_jump_time:
                        self.jump_timer += dt
                        self.velocity_x = -self.jump_strength
                    else:
                        self.is_jumping = False
                        self.velocity_x -= self.gravity * dt
                else:
                    self.is_jumping = False
                    self.velocity_x -= self.gravity * dt

                dx = self.velocity_x * dt
                self.rect.x += dx
                self.rect.y += dy
                
                if self.rect.left <= battle_box.left + 4:
                    self.rect.left = battle_box.left + 4
                    self.velocity_x = 0
                    self.is_jumping = False
                    on_ground = True
                    
                for plat in platforms:
                    if self.rect.bottom > plat.rect.top + 2 and self.rect.top < plat.rect.bottom - 2:
                        if prev_rect.left >= plat.rect.right - 12 and self.rect.left <= plat.rect.right and self.velocity_x <= 0:
                            self.rect.left = plat.rect.right
                            self.velocity_x = 0
                            self.is_jumping = False
                            on_ground = True
                            self.rect.x += plat.dx
                            self.rect.y += plat.dy
                            break
                    
            elif self.gravity_dir == "RIGHT":
                if keys[pygame.K_UP] or keys[pygame.K_w]: dy -= self.speed * dt
                if keys[pygame.K_DOWN] or keys[pygame.K_s]: dy += self.speed * dt
                
                if self.rect.right >= battle_box.right - 4:
                    on_ground = True
                for plat in platforms:
                    if self.rect.bottom > plat.rect.top + 2 and self.rect.top < plat.rect.bottom - 2:
                        if prev_rect.right <= plat.rect.left + 12 and self.rect.right >= plat.rect.left and self.velocity_x >= 0:
                            on_ground = True
                            break

                holding_jump = bool(keys[pygame.K_LEFT] or keys[pygame.K_a])
                if holding_jump:
                    if on_ground and not self.is_jumping:
                        self.is_jumping = True
                        self.jump_timer = 0.0
                        self.velocity_x = self.jump_strength
                        jumped = True
                    elif self.is_jumping and self.jump_timer < self.max_jump_time:
                        self.jump_timer += dt
                        self.velocity_x = self.jump_strength
                    else:
                        self.is_jumping = False
                        self.velocity_x += self.gravity * dt
                else:
                    self.is_jumping = False
                    self.velocity_x += self.gravity * dt

                dx = self.velocity_x * dt
                self.rect.x += dx
                self.rect.y += dy
                
                if self.rect.right >= battle_box.right - 4:
                    self.rect.right = battle_box.right - 4
                    self.velocity_x = 0
                    self.is_jumping = False
                    on_ground = True
                    
                for plat in platforms:
                    if self.rect.bottom > plat.rect.top + 2 and self.rect.top < plat.rect.bottom - 2:
                        if prev_rect.right <= plat.rect.left + 12 and self.rect.right >= plat.rect.left and self.velocity_x >= 0:
                            self.rect.right = plat.rect.left
                            self.velocity_x = 0
                            self.is_jumping = False
                            on_ground = True
                            self.rect.x += plat.dx
                            self.rect.y += plat.dy
                            break
                    
            if jumped:
                try:
                    from assets.audio_manager import AudioManager
                    AudioManager.get_instance().play_sfx("jump")
                except Exception:
                    pass

        if abs(dx) > 0 or abs(dy) > 0:
            self.is_moving_flag = True

        # Clamp to battle box and check wall slam
        hit_wall = False
        if self.rect.left < battle_box.left + 4:
            self.rect.left = battle_box.left + 4
            if self.gravity_dir == "LEFT": self.velocity_x = 0
            if self.is_slamming and self.slam_target_dir == "LEFT": hit_wall = True
        if self.rect.right > battle_box.right - 4:
            self.rect.right = battle_box.right - 4
            if self.gravity_dir == "RIGHT": self.velocity_x = 0
            if self.is_slamming and self.slam_target_dir == "RIGHT": hit_wall = True
        if self.rect.top < battle_box.top + 4:
            self.rect.top = battle_box.top + 4
            if self.gravity_dir == "UP": self.velocity_y = 0
            if self.is_slamming and self.slam_target_dir == "UP": hit_wall = True
        if self.rect.bottom > battle_box.bottom - 4:
            self.rect.bottom = battle_box.bottom - 4
            if self.gravity_dir == "DOWN": self.velocity_y = 0
            if self.is_slamming and self.slam_target_dir == "DOWN": hit_wall = True

        if hit_wall:
            self.is_slamming = False
            self.just_slammed_wall = True
            self.take_damage(self.slam_damage)
                
    def draw(self, screen):
        # Check for custom uploaded soul sprite (separate red and blue)
        custom_surf = None

        try:
            from assets.sprite_manager import SpriteManager
            mgr = SpriteManager.get_instance()
            target_key = "soul_blue" if self.color == "blue" else "soul_red"
            custom_surf = mgr.get_sprite(target_key)
            # Backward compatibility fallback to "soul" if specific key not uploaded
            if custom_surf is None:
                custom_surf = mgr.get_sprite("soul")
        except Exception:
            pass

        if custom_surf is not None:
            surf = pygame.transform.scale(custom_surf, (self.rect.width, self.rect.height))
        else:
            from assets.graphics import HEART_PIXELS, build_surface
            # Build surface on the fly or cache it
            if not hasattr(self, 'red_surf'):
                self.red_surf = build_surface(HEART_PIXELS, 2, color1=(255,0,0), color2=(255,0,0))
                self.blue_surf = build_surface(HEART_PIXELS, 2, color1=(0,162,232), color2=(0,162,232))
            surf = self.red_surf if self.color == "red" else self.blue_surf

        # Rotate blue soul so pointy part faces the direction of gravity
        if self.color == "blue":
            angle = 0
            if self.gravity_dir == "UP":
                angle = 180 # Pointy part points UP
            elif self.gravity_dir == "LEFT":
                angle = 270 # Pointy part points LEFT
            elif self.gravity_dir == "RIGHT":
                angle = 90  # Pointy part points RIGHT
            # When DOWN: angle is 0, pointy part naturally points DOWN
            if angle != 0:
                surf = pygame.transform.rotate(surf, angle)

        # Center the heart on the hitbox
        screen.blit(surf, (self.rect.centerx - surf.get_width()//2, self.rect.centery - surf.get_height()//2))


