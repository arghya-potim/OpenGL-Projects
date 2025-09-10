from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import random
import time

window_width = 500
window_height = 500

width_half = window_width // 2
height_half = window_height // 2

all_balls = []
ball_speed = 0.1
ball_size = 5

blinking = False
paused = False
visible = True

blink_time = time.time()

a, b, c, d, = 0, 0, 0, 0

def conversionToOpenGl(x, y):
    return x - width_half, height_half - y

def create_balls():
    if blinking == True and visible == False:
        glPointSize(ball_size)
        glBegin(GL_POINTS)

        for ball in all_balls:
            glColor4f(a, b, c, d)
            glVertex2f(ball["mx"], ball["my"])
        glEnd()
    else:
        glPointSize(ball_size)
        glBegin(GL_POINTS)

        for ball in all_balls:
            glColor3f(ball["bcr"], ball["bcg"], ball["bcb"])
            glVertex2f(ball["mx"], ball["my"])
        glEnd()

def keyboard(k, x, y):
    global ball_size, paused, blinking

    if k == b"a":
        ball_size = ball_size / 2**0.5
    elif k == b"d":
        ball_size = ball_size * 2**0.5
    elif k == b" ":
        if paused == False: paused = True
        else: paused = False
       
def specialKeyboard(k, x, y):
    global ball_speed
    if k == GLUT_KEY_UP: ball_speed *= 2
    elif k == GLUT_KEY_DOWN: ball_speed /= 2

def mouse(b, s, x, y):
    global blinking

    if b == GLUT_LEFT_BUTTON:
        if s == GLUT_DOWN:
            blinking = not blinking

    elif b == GLUT_RIGHT_BUTTON and s == GLUT_DOWN:
        mouse_x_pos, mouse_y_pos = conversionToOpenGl(x, y)
        x_increment, y_increment = random.choice([(1, 1), (1, -1), (-1, 1), (-1, -1)])
        ball_color_r = random.randint(0, 1)
        ball_color_g = random.randint(0, 1)
        ball_color_b = random.randint(0, 1)
        ball_dict = {
            "mx": mouse_x_pos,
            "my": mouse_y_pos,
            "xi": x_increment,
            "yi": y_increment,
            "bcr": ball_color_r,
            "bcg": ball_color_g,
            "bcb": ball_color_b
        }
        all_balls.append(ball_dict)

def showScreen():
    global a, b, c, d
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glClearColor(a, b, c, d)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(0, 0, 200, 0, 0, 0, 0, 1, 0)

    create_balls()
    glutSwapBuffers()

def animate():
    global visible, blink_time

    if not paused:
        for ball in all_balls:
            ball["mx"] += ball["xi"] * ball_speed
            ball["my"] += ball["yi"] * ball_speed

            if ball["mx"] <= -width_half or ball["mx"] >= width_half:
                ball["xi"], ball["yi"] = random.choice([(1, 1), (1, -1), (-1, 1), (-1, -1)])

            if ball["my"] <= -height_half or ball["my"] >= height_half:
                ball["xi"], ball["yi"] = random.choice([(1, 1), (1, -1), (-1, 1), (-1, -1)])
                
    if not paused:
        if blinking:
            if time.time() - blink_time >= 1.0:
                visible = not visible
                blink_time = time.time()
        elif not blinking:
            visible = True

    glutPostRedisplay()

def init():
    global a, b, c, d
    glClearColor(a, b, c, d)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(104, 1, 1, 1000.0)


glutInit()
glutInitWindowSize(window_width, window_height)
glutInitWindowPosition(0, 0)
glutInitDisplayMode(GLUT_DEPTH | GLUT_DOUBLE | GLUT_RGB)
glutCreateWindow(b"Bouncing Ball task2")

init()
glutDisplayFunc(showScreen)
glutIdleFunc(animate)
glutKeyboardFunc(keyboard)
glutSpecialUpFunc(specialKeyboard)
glutMouseFunc(mouse)
glutMainLoop()