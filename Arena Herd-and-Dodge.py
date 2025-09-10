from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
import time

############################################
# Global State
############################################
# Camera-related variables
camera_pos = [0, 500, 500]
saved_camera_pos = [0, 500, 500]
cam_follow = False  # toggled with right-click

# Player
player_pos = [0.0, 0.0, 0.0]
player_rotate = 0.0  # degrees; facing +Y when 0
player_speed = 6.0
lives = 3
score = 0

# World/Grid
GRID_LENGTH = 1100
HALF_GRID = GRID_LENGTH // 2
TILE = 50

# Critters (reuse of enemy spheres)
enemy_pos_list = []  # list of [x, y]
crit_speed = 2.4

# Beacons
beacons = []  # [x, y, expire_time]
max_beacons = 3
beacon_lifetime = 6.0

# Obstacles (moving cubes/cylinders)
obstacles = []  # dicts: {pos:[x,y], axis:'x'/'y', min:int, max:int, speed:float, size:int}
obstacle_size = 60

# Goal zone rectangle (x0,y0,x1,y1)
goal_zone = (-200, -200, 200, -50)

# Rounds & Timer
round_num = 1
round_time = 60.0
last_time = time.time()

# Misc
keys_down = set()
knockback_cooldown = 0.0

############################################
# Utility
############################################

def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def rand_pos_edge(margin=100):
    # spawn around edges
    side = random.choice(['l', 'r', 't', 'b'])
    if side == 'l':
        return [-HALF_GRID + margin, random.randint(-HALF_GRID + margin, HALF_GRID - margin)]
    if side == 'r':
        return [HALF_GRID - margin, random.randint(-HALF_GRID + margin, HALF_GRID - margin)]
    if side == 't':
        return [random.randint(-HALF_GRID + margin, HALF_GRID - margin), HALF_GRID - margin]
    return [random.randint(-HALF_GRID + margin, HALF_GRID - margin), -HALF_GRID + margin]


def draw_text_2d(x, y, s):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1280, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in s:
        glutBitmapCharacter(GLUT_BITMAP_9_BY_15, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def reset_game():
    global player_pos, player_rotate, lives, score
    global enemy_pos_list, beacons, obstacles
    global round_num, round_time, last_time, crit_speed
    global goal_zone, cam_follow

    player_pos[:] = [0.0, 0.0, 0.0]
    player_rotate = 0.0
    lives = 3
    score = 0
    round_num = 1
    round_time = 60.0
    last_time = time.time()
    cam_follow = False

    # Critters
    enemy_pos_list[:] = [rand_pos_edge() for _ in range(6)]
    crit_speed = 2.4

    # Beacons
    beacons[:] = []

    # Obstacles: two simple lanes
    obstacles[:] = [
        {'pos': [-500.0, -300.0], 'axis': 'x', 'min': -500.0, 'max': 500.0, 'speed': 2.0, 'size': obstacle_size},
        {'pos': [300.0, 400.0], 'axis': 'y', 'min': -500.0, 'max': 500.0, 'speed': -1.5, 'size': obstacle_size}
    ]

    # Goal zone: pick random quadrant each reset
    qx = random.choice([-1, 1])
    qy = random.choice([-1, 1])
    w, h = 300, 150
    cx = qx * random.randint(100, 250)
    cy = qy * random.randint(100, 250)
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    set_goal_zone((x0, y0, x1, y1))


def set_goal_zone(rect):
    global goal_zone
    x0, y0, x1, y1 = rect
    x0 = clamp(x0, -HALF_GRID + TILE, HALF_GRID - TILE)
    x1 = clamp(x1, -HALF_GRID + TILE, HALF_GRID - TILE)
    y0 = clamp(y0, -HALF_GRID + TILE, HALF_GRID - TILE)
    y1 = clamp(y1, -HALF_GRID + TILE, HALF_GRID - TILE)
    goal_zone = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

############################################
# Drawing
############################################

def draw_grid():
    glPushMatrix()
    glBegin(GL_QUADS)
    for x in range(-HALF_GRID, HALF_GRID, TILE):
        for y in range(-HALF_GRID, HALF_GRID, TILE):
            cx = x + TILE // 2
            cy = y + TILE // 2
            # goal zone recolor
            x0, y0, x1, y1 = goal_zone
            if (x >= x0 and x + TILE <= x1 and y >= y0 and y + TILE <= y1):
                glColor4f(0.0, 0.5, 0.0, 1.0)
            else:
                c = 0.85 if ((x // TILE + y // TILE) % 2 == 0) else 0.75
                glColor3f(c, c, c)
            glVertex3f(x, y, 0)
            glVertex3f(x + TILE, y, 0)
            glVertex3f(x + TILE, y + TILE, 0)
            glVertex3f(x, y + TILE, 0)
    glEnd()
    glPopMatrix()


def draw_player():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 18)
    glRotatef(player_rotate, 0, 0, 1)
    glColor3f(0.2, 0.2, 0.9)
    glutSolidSphere(18, 20, 20)  # body
    # nose to show facing
    glTranslatef(0, 22, 0)
    glColor3f(1.0, 1.0, 1.0)
    glutSolidCone(8, 14, 12, 1)
    glPopMatrix()


def draw_beacons():
    glColor3f(1.0, 1.0, 0.0)
    for bx, by, texp in beacons:
        glPushMatrix()
        glTranslatef(bx, by, 5)
        glutSolidSphere(8, 10, 10)
        glPopMatrix()


def draw_critters():
    global score
    now = time.time()
    x0, y0, x1, y1 = goal_zone

    for i in range(len(enemy_pos_list)):
        ex, ey = enemy_pos_list[i]
        # target selection: nearest beacon else player
        target_x, target_y = player_pos[0], player_pos[1]
        if beacons:
            # pick nearest non-expired beacon
            best = None
            bdmin = 1e9
            for bx, by, texp in beacons:
                if texp > now:
                    dx, dy = bx - ex, by - ey
                    d2 = dx * dx + dy * dy
                    if d2 < bdmin:
                        bdmin = d2
                        best = (bx, by)
            if best is not None:
                target_x, target_y = best
        # steering
        dx = target_x - ex
        dy = target_y - ey
        d = math.sqrt(dx * dx + dy * dy) + 1e-6
        vx = (dx / d) * crit_speed + 0.05 * math.sin(now + i)
        vy = (dy / d) * crit_speed + 0.05 * math.cos(now + i)
        ex += vx
        ey += vy
        # clamp in bounds
        ex = clamp(ex, -HALF_GRID + 20, HALF_GRID - 20)
        ey = clamp(ey, -HALF_GRID + 20, HALF_GRID - 20)
        enemy_pos_list[i] = [ex, ey]

        # draw
        glPushMatrix()
        glTranslatef(ex, ey, 16)
        glColor3f(0.85, 0.1, 0.1)
        glutSolidSphere(16, 18, 18)
        glPopMatrix()

        # scoring if inside goal zone
        if (ex >= x0 and ex <= x1 and ey >= y0 and ey <= y1):
            score += 1
            enemy_pos_list[i] = rand_pos_edge()


def draw_obstacles():
    glColor3f(0.1, 0.4, 1.0)
    for ob in obstacles:
        ox, oy = ob['pos']
        sz = ob.get('size', obstacle_size)
        glPushMatrix()
        glTranslatef(ox, oy, 30)
        glutSolidCube(sz)
        glPopMatrix()


def setup_lighting():
    glEnable(GL_COLOR_MATERIAL)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, (0.3, 0.5, 1.0, 0.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 1.0, 1.0, 1.0))


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    # Camera
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    if cam_follow:
        # Follow slightly behind and above the player
        px, py, pz = player_pos
        eye = (px - 120 * math.sin(math.radians(player_rotate)),
               py - 120 * math.cos(math.radians(player_rotate)),
               220)
        center = (px, py, 0)
        gluLookAt(eye[0], eye[1], eye[2], center[0], center[1], center[2], 0, 0, 1)
    else:
        # Fixed angled camera
        gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2], 0, 0, 0, 0, 0, 1)

    draw_grid()
    draw_beacons()
    draw_obstacles()
    draw_critters()
    draw_player()

    # HUD
    glDisable(GL_LIGHTING)
    draw_text_2d(10, 770, f"Score: {score}   Round: {round_num}")
    draw_text_2d(10, 740, f"Lives: {lives}   Time: {int(max(0, round_time))}s")
    draw_text_2d(10, 710, f"Beacons: {len([b for b in beacons if b[2] > time.time()])}/{max_beacons}")
    glEnable(GL_LIGHTING)

    glutSwapBuffers()

############################################
# Simulation
############################################

def update_obstacles(dt):
    for ob in obstacles:
        if ob['axis'] == 'x':
            ob['pos'][0] += ob['speed']
            if ob['pos'][0] < ob['min'] or ob['pos'][0] > ob['max']:
                ob['speed'] *= -1
                ob['pos'][0] = clamp(ob['pos'][0], ob['min'], ob['max'])
        else:
            ob['pos'][1] += ob['speed']
            if ob['pos'][1] < ob['min'] or ob['pos'][1] > ob['max']:
                ob['speed'] *= -1
                ob['pos'][1] = clamp(ob['pos'][1], ob['min'], ob['max'])


def obstacle_collisions():
    global lives, player_pos, knockback_cooldown
    if knockback_cooldown > 0:
        return
    px, py = player_pos[0], player_pos[1]
    for ob in obstacles:
        ox, oy = ob['pos']
        sz = ob.get('size', obstacle_size)
        # approximate collision by distance to center vs radius ~ size/2
        d = math.hypot(px - ox, py - oy)
        if d < sz * 0.5 + 20:
            lives -= 1
            # knockback away from obstacle
            nx, ny = px - ox, py - oy
            nd = math.hypot(nx, ny) + 1e-6
            k = 80.0
            player_pos[0] += (nx / nd) * k
            player_pos[1] += (ny / nd) * k
            player_pos[0] = clamp(player_pos[0], -HALF_GRID + 20, HALF_GRID - 20)
            player_pos[1] = clamp(player_pos[1], -HALF_GRID + 20, HALF_GRID - 20)
            knockback_cooldown = 0.8
            break


def advance_round():
    global round_num, round_time, crit_speed
    # next round
    round_num += 1
    round_time = max(30.0, 60.0 - 5.0 * round_num)
    # add more critters
    add_n = 2 if round_num <= 6 else 1
    for _ in range(add_n):
        enemy_pos_list.append(rand_pos_edge())
    # speed up critters and obstacles a bit
    crit_speed *= 1.08
    for ob in obstacles:
        ob['speed'] *= 1.1
    # move goal to another quadrant
    qx = random.choice([-1, 1])
    qy = random.choice([-1, 1])
    w, h = random.choice([(300, 150), (250, 200)])
    cx = qx * random.randint(80, 300)
    cy = qy * random.randint(80, 300)
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    set_goal_zone((x0, y0, x1, y1))


def idle():
    global last_time, round_time, beacons, knockback_cooldown
    global lives

    now = time.time()
    dt = now - last_time
    last_time = now

    # expire beacons
    beacons = [b for b in beacons if b[2] > now]

    # move obstacles
    update_obstacles(dt)

    # obstacle-player collisions
    obstacle_collisions()

    # timer & rounds
    if lives > 0:
        round_time -= dt
        if round_time <= 0:
            advance_round()

    # limit knockback frequency
    if knockback_cooldown > 0:
        knockback_cooldown -= dt
        if knockback_cooldown < 0:
            knockback_cooldown = 0

    glutPostRedisplay()

############################################
# Input
############################################

def key_down(key, x, y):
    global keys_down
    if isinstance(key, bytes):
        k = key.decode('utf-8')
    else:
        k = key

    if k == 'r':
        reset_game()
        return

    keys_down.add(k)
    handle_movement()


def key_up(key, x, y):
    if isinstance(key, bytes):
        k = key.decode('utf-8')
    else:
        k = key
    if k in keys_down:
        keys_down.remove(k)


def handle_movement():
    # WASD + rotation with Q/E (optional); here WASD relative to facing
    global player_pos, player_rotate
    # compute direction vectors
    rad = math.radians(player_rotate)
    forward = (math.sin(rad), math.cos(rad))  # facing +Y at 0 deg
    right = (math.cos(rad), -math.sin(rad))

    vx, vy = 0.0, 0.0
    if 'w' in keys_down:
        vx += forward[0]
        vy += forward[1]
    if 's' in keys_down:
        vx -= forward[0]
        vy -= forward[1]
    if 'a' in keys_down:
        vx -= right[0]
        vy -= right[1]
    if 'd' in keys_down:
        vx += right[0]
        vy += right[1]

    # rotation (optional)
    if 'q' in keys_down:
        player_rotate += 2.0
    if 'e' in keys_down:
        player_rotate -= 2.0

    # normalize movement
    l = math.hypot(vx, vy)
    if l > 0:
        vx /= l
        vy /= l
        player_pos[0] += vx * player_speed
        player_pos[1] += vy * player_speed
        player_pos[0] = clamp(player_pos[0], -HALF_GRID + 20, HALF_GRID - 20)
        player_pos[1] = clamp(player_pos[1], -HALF_GRID + 20, HALF_GRID - 20)


def special_keys(key, x, y):
    # Arrow keys can adjust camera angle or speed if needed; keep no-op or mild rotate
    pass


def mouse(button, state, x, y):
    global cam_follow, beacons
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        # drop beacon at player head
        now = time.time()
        # cleanse expired first so slots free up naturally
        beacons = [b for b in beacons if b[2] > now]
        if len(beacons) < max_beacons:
            beacons.append([player_pos[0], player_pos[1], now + beacon_lifetime])
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        cam_follow = not cam_follow

############################################
# GL/Window Setup
############################################

def init_gl():
    glClearColor(0.05, 0.07, 0.09, 1.0)
    glEnable(GL_DEPTH_TEST)
    glShadeModel(GL_SMOOTH)
    setup_lighting()


def reshape(width, height):
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60.0, width / float(max(1, height)), 1.0, 5000.0)
    glMatrixMode(GL_MODELVIEW)

############################################
# Main
############################################

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1280, 800)
    glutCreateWindow(b"Critter Herding")
    init_gl()
    reset_game()

    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutIdleFunc(idle)
    glutKeyboardFunc(key_down)
    glutKeyboardUpFunc(key_up)
    glutMouseFunc(mouse)
    glutSpecialFunc(special_keys)

    glutMainLoop()


if __name__ == '__main__':
    main()
