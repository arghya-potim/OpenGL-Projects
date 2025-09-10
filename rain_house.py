import random
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

global a, b, c
a, b, c = 0, 0, 1
global rains
global drops
drops = 100
global tilt
tilt = 0

def iterate():
    glViewport(0, 0, 500, 500)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, 500, 0.0, 500, 0.0, 1.0)
    glMatrixMode (GL_MODELVIEW)
    glLoadIdentity()
    
def draw_shapes():
    glPointSize(10)

    global a, b, c

    glBegin(GL_TRIANGLES)
    glColor3f(a, b, c)

    glVertex2f(500, 250)
    glVertex2f(0, 250)
    glVertex2f(500, 500)

    glVertex2f(0, 500)
    glVertex2f(0, 250)
    glVertex2f(500, 500)

    glEnd()



    glBegin(GL_TRIANGLES) 
    glColor3f(0, 0.5, 0)

    glVertex2f(0, 250)
    glVertex2f(20, 300)
    glVertex2f(40, 250)

    glVertex2f(40, 250)
    glVertex2f(60, 300)
    glVertex2f(80, 250)

    glVertex2f(80, 250)
    glVertex2f(100, 300)
    glVertex2f(120, 250)

    glVertex2f(120, 250)
    glVertex2f(140, 300)
    glVertex2f(160, 250)

    glVertex2f(160, 250)
    glVertex2f(180, 300)
    glVertex2f(200, 250)

    glVertex2f(200, 250)
    glVertex2f(220, 300)
    glVertex2f(240, 250)

    glVertex2f(240, 250)
    glVertex2f(260, 300)
    glVertex2f(280, 250)

    glVertex2f(280, 250)
    glVertex2f(300, 300)
    glVertex2f(320, 250)

    glVertex2f(320, 250)
    glVertex2f(340, 300)
    glVertex2f(360, 250)

    glVertex2f(360, 250)
    glVertex2f(380, 300)
    glVertex2f(400, 250)

    glVertex2f(400, 250)
    glVertex2f(420, 300)
    glVertex2f(440, 250)

    glVertex2f(440, 250)
    glVertex2f(460, 300)
    glVertex2f(480, 250)

    glVertex2f(480, 250)
    glVertex2f(500, 300)
    glVertex2f(500, 250)

    glEnd()



    glBegin(GL_TRIANGLES) 
    glColor3f(0.2, 0.1, 0.1)
    glVertex2f(0, 0)
    glVertex2f(0, 250)
    glVertex2f(500, 0)

    glVertex2f(500, 250)
    glVertex2f(0, 250)
    glVertex2f(500, 0)

    glEnd()



    glBegin(GL_TRIANGLES) 
    glColor3f(5, 5, 5)

    glVertex2f(140, 250)
    glVertex2f(140, 100)
    glVertex2f(340, 100)

    glVertex2f(340, 100)
    glVertex2f(340, 250)
    glVertex2f(140, 250)



    glEnd()

    glBegin(GL_TRIANGLES)
    glColor3f(.1,1,1)
    glVertex2f(120, 250)
    glVertex2f(360, 250)
    glVertex2f(240, 350)
    glEnd()

    glBegin(GL_TRIANGLES) 
    glColor3f(.1,1,1)

    glVertex2f(160, 200)
    glVertex2f(160, 150)
    glVertex2f(200, 150)

    glVertex2f(200, 150)
    glVertex2f(200, 200)
    glVertex2f(160, 200)

    glVertex2f(280, 200)
    glVertex2f(280, 150)
    glVertex2f(320, 150)

    glVertex2f(320, 150)
    glVertex2f(320, 200)
    glVertex2f(280, 200)

    glVertex2f(220, 200)
    glVertex2f(220, 100)
    glVertex2f(260, 100)

    glVertex2f(260, 100)
    glVertex2f(260, 200)
    glVertex2f(220, 200)

    glEnd()

    glBegin(GL_LINES) 
    glColor3f(0, 0, 0)

    glVertex2f(160, 170)
    glVertex2f(200, 170)

    glVertex2f(180, 150)
    glVertex2f(180, 200)

    glVertex2f(280, 170)
    glVertex2f(320, 170)

    glVertex2f(300, 200)
    glVertex2f(300, 150)


    glEnd()

    glBegin(GL_POINTS) 
    glColor3f(0, 0, 0)
    glVertex2f(255, 150)
    glEnd()

rains = [(random.randint(330, 600), random.randint(-400, 600), random.randint(100, 600)) for _ in range(drops)]

def rain_fall():
    global rains, tilt
    glBegin(GL_LINES)
    start = 0
    while start <(len(rains)):
        p1 = rains[start][0]
        p2 = rains[start][1]
        l = rains[start][2]
        colorList = [(0,0,139),(100, 64.7, 0)]
        choice = random.choice([0,1])
        r, g, b = colorList[choice]
        glColor3f(r, g, b)
        glVertex2f(p1, p2)
        glVertex2f(tilt + p1, l + p2)
        start += 1
    glEnd()

def rain_animation():
    global rains
    start = 0

    while start < len(rains):
         new_rain = [(random.randint(0, 500), random.randint(0, 500), random.randint(10,100)) for _ in range(len(rains))]
         start += 1
    rains=new_rain
    glutPostRedisplay()

def rain_tilt(key, x, y):
        global tilt
        if key==GLUT_KEY_RIGHT: tilt-=1.0
        elif key==GLUT_KEY_LEFT: tilt+=1.0

def sky_change(key, x, y):
    global a, b, c
    if key== b'a':
            a-=0.1
            b-=0.1
            c-=0.1
    elif key==b'd':
            a+=0.1
            b+=0.1
            c+=0.1

def show_screen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    iterate()
    glColor3f(1.0, 1.0, 0.0) 
    draw_shapes()
    rain_fall()

    glutSwapBuffers()

glutInit()
glutInitDisplayMode(GLUT_DEPTH | GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(500, 500)  
glutInitWindowPosition(0, 0)
glutCreateWindow(b"Rain House Task1")
glutDisplayFunc(show_screen)

glutIdleFunc(rain_animation)
glutSpecialFunc(rain_tilt)
glutKeyboardFunc(sky_change)

glutMainLoop()