import pygame

# 1 = Color, 0 = Transparent, 2 = White
HEART_PIXELS = [
    [0,1,1,0,0,0,1,1,0],
    [1,1,1,1,0,1,1,1,1],
    [1,1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1,1],
    [0,1,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,1,0,0],
    [0,0,0,1,1,1,0,0,0],
    [0,0,0,0,1,0,0,0,0]
]

# A basic bone segment and endcap
BONE_TOP = [
    [0,1,1,0,1,1,0],
    [1,2,2,1,2,2,1],
    [1,2,2,2,2,2,1],
    [0,1,2,2,2,1,0],
    [0,0,1,2,1,0,0]
]

BONE_MID = [
    [0,0,1,2,1,0,0]
]

BLASTER_PIXELS = [
    [0,0,0,1,1,1,1,1,1,1,0,0,0],
    [0,0,1,2,2,2,2,2,2,2,1,0,0],
    [0,1,2,2,2,2,2,2,2,2,2,1,0],
    [1,2,2,0,0,2,2,2,0,0,2,2,1],
    [1,2,2,0,0,2,2,2,0,0,2,2,1],
    [1,2,2,2,2,1,1,1,2,2,2,2,1],
    [1,2,2,2,1,0,0,0,1,2,2,2,1],
    [0,1,2,2,2,1,1,1,2,2,2,1,0],
    [0,0,1,1,2,2,2,2,2,1,1,0,0],
    [0,0,0,0,1,1,2,1,1,0,0,0,0],
    [0,0,0,0,1,0,1,0,1,0,0,0,0],
    [0,0,0,0,1,0,1,0,1,0,0,0,0]
]

BOSS_PIXELS = [
    [0,0,0,0,1,1,1,1,1,0,0,0,0],
    [0,0,0,1,2,2,2,2,2,1,0,0,0],
    [0,0,1,2,0,2,2,2,0,2,1,0,0],
    [0,0,1,2,0,2,2,2,0,2,1,0,0],
    [0,0,1,2,2,1,1,1,2,2,1,0,0],
    [0,0,1,2,2,2,2,2,2,2,1,0,0],
    [0,0,0,1,1,2,2,2,1,1,0,0,0],
    [0,0,0,1,0,1,1,1,0,1,0,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,0],
    [1,3,3,3,3,3,3,3,3,3,3,3,1],
    [1,3,3,3,3,3,3,3,3,3,3,3,1],
    [1,3,3,3,3,3,3,3,3,3,3,3,1],
    [1,1,1,4,4,1,1,1,4,4,1,1,1],
    [0,0,1,4,4,1,0,1,4,4,1,0,0],
    [0,0,1,1,1,1,0,1,1,1,1,0,0]
]
# 3 = Blue/Jacket, 4 = Shorts

def build_surface(pixel_array, scale, color1=(255,0,0), color2=(255,255,255), color3=(0,162,232), color4=(200,200,200)):
    h = len(pixel_array)
    w = len(pixel_array[0])
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        for x in range(w):
            val = pixel_array[y][x]
            if val == 1: surf.set_at((x, y), color1)
            elif val == 2: surf.set_at((x, y), color2)
            elif val == 3: surf.set_at((x, y), color3)
            elif val == 4: surf.set_at((x, y), color4)
            
    if scale > 1:
        surf = pygame.transform.scale(surf, (w * scale, h * scale))
    return surf

def create_bone_surface(width, height, color):
    # Check if a custom sprite is available
    try:
        from assets.sprite_manager import SpriteManager
        mgr = SpriteManager.get_instance()
        custom_key = "bone"
        # Determine if it's blue or orange bone
        if color == (0, 162, 232):
            custom_key = "bone_blue"
        elif color == (255, 127, 39):
            custom_key = "bone_orange"
            
        custom_surf = mgr.get_sprite(custom_key)
        # If blue/orange specific isn't uploaded, fall back to base bone if uploaded
        if custom_surf is None and custom_key != "bone":
            custom_surf = mgr.get_sprite("bone")
            
        if custom_surf is not None:
            return pygame.transform.scale(custom_surf, (max(1, int(width)), max(1, int(height))))
    except Exception as e:
        pass

    # Determine scale based on width. The top cap is 7 pixels wide.
    # To match 'width', we scale the bone.
    cap = build_surface(BONE_TOP, 1, color1=color, color2=(255,255,255))
    mid = build_surface(BONE_MID, 1, color1=color, color2=(255,255,255))
    
    # We want final width to be `width`. Scale X and Y uniformly.
    scale_x = max(1, width / 7.0)
    cap = pygame.transform.scale(cap, (int(7 * scale_x), int(5 * scale_x)))
    
    cap_h = cap.get_height()
    
    # The middle section needs to fill the remaining height
    mid_h = max(1, height - (cap_h * 2))
    mid = pygame.transform.scale(mid, (int(7 * scale_x), mid_h))
    
    final_surf = pygame.Surface((int(7 * scale_x), height), pygame.SRCALPHA)
    final_surf.blit(cap, (0, 0))
    final_surf.blit(mid, (0, cap_h))
    
    # Bottom cap is inverted top cap
    bottom_cap = pygame.transform.flip(cap, False, True)
    final_surf.blit(bottom_cap, (0, cap_h + mid_h))
    
    return pygame.transform.scale(final_surf, (width, height))

