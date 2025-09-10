from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
import time



camera_pos = (0,500,500)
cam_toggle = False
player_pos = (0, 0, 0)
player_rotate = 0
saved_camera_pos = (0, 500, 500)

enemy_pos_list = []
enemy_scale_dir = 1

bullets = []
bullet_speed = 20
max_missed = 10
missed = 0
score = 0
lives = 5
game_over = False
shots_fired = 0
max_bullets = 10

cheat_mode = False
cheat_camera = False
fovY = 120
GRID_LENGTH = 1100
rand_var = 423

def draw_player():
    global player_pos, player_rotate
    player_x, player_y, player_z = player_pos
    pr= player_rotate

    glPushMatrix()

    glTranslatef(player_x, player_y, player_z)
    glScalef(0.5, 0.5, 0.5)
    glRotate(pr, 0, 0, 1)

    if game_over:
        glRotatef(90,1,0,0)

    glPushMatrix()
    glColor3f(1, 0, 1)
    glTranslatef(-35,0,0)
    gluCylinder(gluNewQuadric(), 10, 30, 79, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(1,0,1)
    glTranslatef(35, 0, 0)
    gluCylinder(gluNewQuadric(), 10, 30, 79, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 1, 1)
    glTranslatef(0, 0, 80)  
    glutSolidCube(100)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 1)
    glTranslatef(-35, 30, 80)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 20, 5, 100, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 0)
    glTranslatef(0, 40, 80)  
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 20, 5, 100, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 1)
    glTranslatef(35, 30, 80)   
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 20, 5, 100, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(1, 0.8, 0.6)
    glTranslatef(0, 0, 150) 
    glutSolidSphere(40, 20, 20)
    glPopMatrix()

    glPopMatrix()

def spawn_enemies():
    global enemy_pos_list
    for i in range(5):
        x = random.randint(-400,400)
        y = random.randint(-400,400)
        enemy_pos_list.append((x,y))
    

def spawn_bullets():
    global bullets, player_pos, player_rotate

    bullets.clear()
    player_x, player_y, player_z = player_pos
    pr = math.radians(player_rotate)

    distance_x = -math.sin(pr)
    distance_y = math.cos(pr)

    for i in range(10):
        bullet_x = player_x
        bullet_y = player_y + 40
        bullet_z = player_z + 80 + (i * 5)

        bullets.append([bullet_x, bullet_y, bullet_z, distance_x, distance_y])

def draw_enemy():
    global enemy_pos_list, player_pos, game_over, GRID_LENGTH, lives
    if game_over:
        return

    player_x, player_y, player_z = player_pos
    half = GRID_LENGTH * 0.5
    speed = .2

    for i in range(len(enemy_pos_list)):
        ex, ey = enemy_pos_list[i]
        distance_x = player_x - ex
        distance_y = player_y - ey
        dist = math.sqrt(distance_x*distance_x + distance_y*distance_y)

        if dist < 60: 
            lives -= 1
            enemy_pos_list[i] = (random.randint(-400, 400), random.randint(-400, 400))
            if lives <= 0:
                game_over = True
                return

        ex, ey = enemy_pos_list[i]
        if (player_x > ex) and (player_y > ey):
            ex += speed
            ey += speed
        if (player_x < ex) and (player_y < ey):
            ex -= speed
            ey -= speed
        if (player_y > ey) and (player_x < ex):
            ey += speed
            ex -= speed
        if (player_y < ey) and (player_x > ex):
            ey -= speed
            ex += speed
        if player_x == ex:
            if player_y > ey:
                ey += speed
            elif player_y < ey:
                ey -= speed
        if player_y == ey:
            if player_x > ex:
                ex += speed
            elif player_x < ex:
                ex -= speed

        ex = max(-half, min(half, ex))
        ey = max(-half, min(half, ey))
        enemy_pos_list[i] = (ex, ey)

        glPushMatrix()
        glTranslatef(ex, ey, 40)
        glColor3f(1, 0, 0)
        scale = 1.0 + 0.1 * math.sin(time.time() * 3.0)
        glScalef(scale, scale, scale)
        gluSphere(gluNewQuadric(), 50, 10, 10)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(ex, ey, 80)
        glColor3f(0, 0, 0)
        scale = 1.0 + 0.1 * math.sin(time.time() * 3.0)
        glScalef(scale, scale, scale)
        gluSphere(gluNewQuadric(), 25, 10, 10)
        glPopMatrix()

def draw_bullets():
    global bullets, bullet_speed, enemy_pos_list, score, missed, max_missed, game_over

    new_bullets = []
    for b in bullets:
        bullet_x, bullet_y, bullet_z, distance_x, distance_y = b

        bullet_x += distance_x * bullet_speed
        bullet_y += distance_y * bullet_speed

        hit = False
        for i in range(len(enemy_pos_list)):
            ex, ey = enemy_pos_list[i]
            dist = math.sqrt((bullet_x - ex) ** 2 + (bullet_y - ey) ** 2)
            if dist < 50:
                score += 1
                enemy_pos_list[i] = (random.randint(-400, 400), random.randint(-400, 400))  # respawn enemy
                hit = True
                break

        if not hit:
            if abs(bullet_x) < GRID_LENGTH / 2 and abs(bullet_y) < GRID_LENGTH / 2:
                glPushMatrix()
                glTranslatef(bullet_x, bullet_y, bullet_z)
                glColor3f(1, 1, 0)
                glutSolidSphere(10, 10, 10)
                glPopMatrix()
                new_bullets.append([bullet_x, bullet_y, bullet_z, distance_x, distance_y])
            else:
                missed += 1
                if missed >= max_missed:
                    game_over = True
    bullets = new_bullets

def draw_shapes():
    draw_player()
    draw_enemy()
    draw_bullets()
    
def draw_grid():
    global GRID_LENGTH

    tiles = 11
    half = GRID_LENGTH * 0.5
    cell = GRID_LENGTH / tiles

    glBegin(GL_QUADS)
    for r in range(tiles):
        for c in range(tiles):
            x0 = -half + c * cell
            y0 = -half + r * cell
            x1 = x0 + cell
            y1 = y0 + cell

            if (r + c) & 1:
                glColor3f(1.0, 1.0, 1.0)      
            else:
                glColor3f(0.2, 0.2, 0.2)      

            glVertex3f(x0, y1, 0.0)  
            glVertex3f(x1, y1, 0.0)  
            glVertex3f(x1, y0, 0.0)  
            glVertex3f(x0, y0, 0.0)  
    
    h = GRID_LENGTH // 2
    glColor3f(1,1,0)
    glVertex3f(-h, h, 0)
    glVertex3f(-h, h, 60)
    glVertex3f(-h, -h, 60)
    glVertex3f(-h, -h, 0)
    glColor3f(0,1,1)
    glVertex3f(h, h, 0)
    glVertex3f(h, h, 60)
    glVertex3f(h, -h, 60)
    glVertex3f(h, -h, 0)
    glColor3f(1,0,1)
    glVertex3f(-h, h, 0)
    glVertex3f(-h, h, 60)
    glVertex3f(h, h, 60)
    glVertex3f(h, h, 0)
    glColor3f(0,0,1)
    glVertex3f(-h, -h, 0)
    glVertex3f(-h, -h, 60)
    glVertex3f(h, -h, 60)
    glVertex3f(h, -h, 0)

    glEnd()

def cheat_auto_shoot():
    global player_pos, player_rotate, bullets, enemy_pos_list, bullet_speed, game_over

    if game_over or not enemy_pos_list:
        return

    player_x, player_y, player_z = player_pos

    enemy = None
    for ex, ey in enemy_pos_list:
            enemy = (ex, ey)

    if enemy:
        ex, ey = enemy

        distance_x = ex - player_x
        distance_y = ey - player_y
        angle = math.degrees(math.atan2(-distance_x, distance_y))
        player_rotate = angle

        pr = math.radians(player_rotate)
        distance_x = -math.sin(pr)
        distance_y = math.cos(pr)
        bullet_x = player_x
        bullet_y = player_y + 40
        bullet_z = player_z + 80

        if len(bullets) < 1:
            bullets.append([bullet_x, bullet_y, bullet_z, distance_x, distance_y])

def setupCamera():
    global camera_pos, cheat_camera, player_pos, player_rotate

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if cheat_camera:
        player_x, player_y, player_z = player_pos
        head_x, head_y, head_z = player_x, player_y, player_z + 121
        angle = math.radians(player_rotate)
        distance_x = -math.sin(angle)
        distance_y = math.cos(angle)

        cam_x, cam_y, cam_z = camera_pos
        target_x = head_x + distance_x * 100
        target_y = head_y + distance_y * 100
        target_z = head_z

        gluLookAt(cam_x, cam_y, cam_z,
                  target_x, target_y, target_z,
                  0, 0, 1)
    else:
        x, y, z = camera_pos
        gluLookAt(x, y, z,
                  0, 0, 0,
                  0, 0, 1)

def specialKeyListener(key, x, y):
    global camera_pos
    x, y, z = camera_pos
    if key == GLUT_KEY_UP:
        y +=10
    if key == GLUT_KEY_DOWN:
        y -=10
    if key == GLUT_KEY_LEFT:
        x -= 10
    if key == GLUT_KEY_RIGHT:
        x += 10 
    camera_pos = (x, y, z)

def keyboardListener(key, x, y):
    global player_pos, player_rotate, enemy_pos_list, enemy_scale_dir, game_over
    global lives, cheat_mode, cheat_camera, camera_pos, cam_toggle, saved_camera_pos
    global bullets, bullet_speed, max_missed, missed, score, shots_fired

    player_x, player_y, player_z = player_pos
    pr = player_rotate
    speed = 30

    if not game_over:

        angle = math.radians(pr)
        dx = -math.sin(angle)
        dy = math.cos(angle)

        if key == b'w':  
            player_x += dx * speed
            player_y += dy * speed
        if key == b's':  
            player_x -= dx * speed
            player_y -= dy * speed

        if not cheat_camera:
            if key == b'a':  
                pr += 10
            if key == b'd':  
                pr -= 10
        else:
            if key == b'a':  
                pr += 10
            if key == b'd':  
                pr -= 10

        if cheat_camera:
            head_x, head_y, head_z = player_x, player_y, player_z + 150
            angle = math.radians(pr)
            distance_x = -math.sin(angle)
            distance_y = math.cos(angle)
            cam_distance = 50
            camera_pos = (head_x + distance_x * cam_distance, head_y + distance_y * cam_distance, head_z)
        if key == b'c':
            cheat_mode = not cheat_mode
    if key == b'r':
            player_x = 0
            player_y = 0
            player_z = 0
            player_pos = (0, 0, 0)
            player_rotate = 0
            enemy_pos_list = []
            enemy_scale_dir = 1
            bullets = []
            bullet_speed = 20
            max_missed = 10
            missed = 0
            score = 0
            lives = 5
            shots_fired = 0
            game_over = False
            cheat_mode = False
            cheat_camera = False
            spawn_enemies()

    player_pos = (player_x, player_y, player_z)
    player_rotate = pr

def mouseListener(button, state, x, y):
    global bullets, player_pos, player_rotate, bullet_speed, game_over, cheat_camera, camera_pos
    global saved_camera_pos

    player_x, player_y, player_z = player_pos
    pr = player_rotate

    if game_over:
        return

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        player_x, player_y, player_z = player_pos
        pr = math.radians(player_rotate)

        distance_x = -math.sin(pr)
        distance_y = math.cos(pr)

        bullet_x = player_x
        bullet_y = player_y + 40
        bullet_z = player_z + 80

        bullets.append([bullet_x, bullet_y, bullet_z, distance_x, distance_y])
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if not cheat_camera:
                saved_camera_pos = camera_pos
                head_x, head_y, head_z = player_x, player_y, player_z + 150
                angle = math.radians(pr)
                distance_x = -math.sin(angle)
                distance_y = math.cos(angle)
                cam_distance = 50
                camera_pos = (head_x + distance_x * cam_distance, head_y + distance_y * cam_distance, head_z)
                cheat_camera = True
        else:
                camera_pos = saved_camera_pos
                cheat_camera = False

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def showScreen():
    global lives, score, bullets, missed
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    setupCamera()
    draw_grid()
    draw_shapes()
    draw_text(10, 770, f"Score : {score}")
    draw_text(10, 740, f"Lives: {lives}")
    draw_text(10, 710, f"missed :{missed}")
    glutSwapBuffers()

def idle():
    global cheat_mode
    if cheat_mode:
        cheat_auto_shoot()
    glutPostRedisplay()

glutInit()
spawn_enemies()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  
glutInitWindowSize(1000, 800)  
glutInitWindowPosition(0, 0) 
wind = glutCreateWindow(b"Call of Free Fire: BattleGround")  
glutDisplayFunc(showScreen)
glutKeyboardFunc(keyboardListener) 
glutSpecialFunc(specialKeyListener)
glutMouseFunc(mouseListener)
glutIdleFunc(idle) 
glutMainLoop()