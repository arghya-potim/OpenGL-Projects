from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import random
import time
last_time = time.time()

window_width, window_height = 400, 600
diamond_size = 24

WHITE = (1, 1, 1)
RED = (1, 0, 0) 
diamond_color = (1, 1, 1)

paused = False
game_over = False
score = 0

catcher_x = 155
catcher_y = 40
catcher_alive = True
catcher_color = WHITE

back_arrow_area = [10, 50, 550, 590]      
pause_button_area = [180, 220, 550, 590] 
cross_button_area = [350, 390, 550, 590]  

diamond_x = random.randint(diamond_size//2, window_width - diamond_size)
diamond_y = window_height - diamond_size
diamond_speed = 3

def findZone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    if dx >= 0 and dy >= 0 and abs(dy) <= abs(dx): return 0
    elif dx >= 0 and dy >= 0 and abs(dy) >= abs(dx): return 1
    elif dx < 0 and dy >= 0 and abs(dy) >= abs(dx): return 2
    elif dx < 0 and dy >= 0 and abs(dy) <= abs(dx): return 3
    elif dx < 0 and dy < 0 and abs(dy) <= abs(dx): return 4
    elif dx < 0 and dy < 0 and abs(dy) >= abs(dx): return 5
    elif dx >= 0 and dy < 0 and abs(dy) >= abs(dx): return 6
    else: return 7

def forward_transformation(x, y, z):
    if z == 0: return x, y
    if z == 1: return y, x
    if z == 2: return y, -x
    if z == 3: return -x, y
    if z == 4: return -x, -y
    if z == 5: return -y, -x
    if z == 6: return -y, x
    return x, -y

def backward_transformation(x, y, z):
    if z == 0: return x, y
    if z == 1: return y, x
    if z == 2: return -y, x
    if z == 3: return -x, y
    if z == 4: return -x, -y
    if z == 5: return -y, -x
    if z == 6: return y, -x
    return x, -y

def mid_point_algo(x1, y1, x2, y2, color = WHITE):
    zone = findZone(x1, y1, x2, y2)
    a, b = forward_transformation(x1, y1, zone)
    c, d = forward_transformation(x2, y2, zone)
    dx = c - a
    dy = d - b
    d_initial = 2 * dy - dx
    increment_E = 2 * dy
    increment_NE = 2 * (dy - dx)
    a, b, c, d = int(a), int(b), int(c), int(d)

    while a <= c:
        draw_x, draw_y = backward_transformation(a, b, zone)
        glBegin(GL_POINTS)
        glColor3f(*color)
        glVertex2f(draw_x, draw_y)
        glEnd()
        if d_initial >= 0:
            a += 1
            b += 1
            d_initial += increment_NE
        else:
            a += 1
            d_initial += increment_E

def draw_arrow():
    color = (0, 1, 1)
    mid_point_algo(10, 570, 50, 570, color)
    mid_point_algo(10, 570, 20, 590, color)
    mid_point_algo(10, 570, 20, 550, color)

def draw_cross():
    color = (1, 0, 0)
    mid_point_algo(360, 560, 380, 590, color)
    mid_point_algo(360, 590, 380, 560, color)

def draw_play():
    color = (1, 0.65, 0)
    mid_point_algo(188, 555, 188, 585, color)
    mid_point_algo(188, 585, 210, 570, color)
    mid_point_algo(188, 555, 210, 570, color)

def draw_pause():
    color = (1, 0.65, 0)
    mid_point_algo(190, 565, 190, 590, color)
    mid_point_algo(208, 565, 208, 590, color)

def draw_buttons():
    draw_arrow()
    draw_cross()
    if paused:  
        draw_play()
    else:draw_pause()
        
def draw_catcher():
    global game_over, catcher_color, catcher_x
    if  game_over != True:
        catcher_color = WHITE
    else:
        catcher_color = RED 

    move = 155
    dx = int(catcher_x - move)
    mid_point_algo(155 + dx, 40, 245 + dx, 40, catcher_color)
    mid_point_algo(180 + dx, 20, 215 + dx, 20, catcher_color)
    mid_point_algo(155 + dx, 40, 180 + dx, 20, catcher_color)
    mid_point_algo(245 + dx, 40, 215 + dx, 20, catcher_color)

def draw_diamond():
    global diamond_color, diamond_x, diamond_y
    top_x = diamond_x
    top_y = diamond_y

    height = diamond_size + 12
    width = diamond_size

    bottom_x = top_x
    bottom_y = top_y - height

    center_x = top_x
    center_y = top_y - height // 2

    left_x = center_x - width // 2
    left_y = center_y

    right_x = center_x + width // 2
    right_y = center_y

    mid_point_algo(top_x, top_y, right_x, right_y, diamond_color)
    mid_point_algo(right_x, right_y, bottom_x, bottom_y, diamond_color)
    mid_point_algo(bottom_x, bottom_y, left_x, left_y, diamond_color)
    mid_point_algo(left_x, left_y, top_x, top_y, diamond_color)

def check_button(btn, mouse_x, mouse_y):
    if btn[0] <= mouse_x <= btn[1]:
        if btn[2] <= mouse_y <= btn[3]:
            return True
        else: return False
    else: return False

def idle():
    if not game_over and not paused:
        diamond_fall()
        glutPostRedisplay()

def diamond_fall():
    global diamond_y, diamond_x, diamond_speed,diamond_color, score, last_time, game_over, catcher_alive

    current = time.time()
    delta_time = current - last_time
    last_time = current

    diamond_y -= diamond_speed * delta_time * 60
    
    if (diamond_y <= 40 and
        diamond_y + 24 >= 20 and
        diamond_x + 12 >= catcher_x and
        diamond_x + 12  <= catcher_x + 95):
                    score += 1
                    print(score)
                    diamond_x = random.randint(diamond_size//2, window_width - diamond_size)
                    diamond_y = 600 - 24
                    diamond_speed += 0.5
                    diamond_color = (random.uniform(0.65,1), random.uniform(0.65,1), random.uniform(0.65,1))
    
    elif diamond_y  < 0:
        print("Game Over! Final Score:", score)
        game_over = True
        catcher_alive = False

def keyboard(key, x, y):
    global catcher_x, game_over, paused
    if not (paused or game_over):
        if key == b"a":
            catcher_x = max(0, catcher_x - 16)
        elif key == b"d":
            catcher_x = min(400 - 90, catcher_x + 16)
    
def mouse(button, state, mouse_x, mouse_y):
    global paused, last_time,game_over, score, diamond_x, diamond_y, diamond_speed, catcher_alive, diamond_color, catcher_x
    mouse_y = 600 - mouse_y
    if state != GLUT_DOWN:
        return
    if check_button(back_arrow_area, mouse_x, mouse_y):
        print("restarting")  
        score = 0
        diamond_speed = 3
        diamond_x = random.randint(diamond_size//2, window_width - diamond_size)
        diamond_y = window_height - diamond_size
        diamond_color = (1,1,1)
        catcher_alive = True
        game_over = False
        paused = False
        last_time = time.time()
        catcher_x = 155

    elif check_button(pause_button_area, mouse_x, mouse_y):
        paused = not paused
        catcher_alive = False
        last_time = time.time()

    elif check_button(cross_button_area, mouse_x, mouse_y):
        print("Final Score:", score)  
        glutLeaveMainLoop()

def display():
    global game_over, catcher_alive
    glClear(GL_COLOR_BUFFER_BIT)
    draw_buttons()
    if not game_over:
        draw_diamond()
    draw_catcher()
    glutSwapBuffers()

glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(window_width, window_height)
glutCreateWindow(b"Catch the Diamonds!")
glClearColor(0,0,0, 1)
gluOrtho2D(0, window_width, 0, window_height)
glutDisplayFunc(display)
glutKeyboardFunc(keyboard)
glutMouseFunc(mouse)
glutIdleFunc(idle)
glutMainLoop()