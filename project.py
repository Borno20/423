from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
import time

# Arena constants
ARENA_SIZE = 2000
ROAD_HEIGHT = 400
BUILDING_Y_MIN = 400
DOOR_X_MIN = 50
DOOR_X_MAX = 150
DOOR_Y = 400
HALLWAY_X_MAX = 400
HALLWAY_Y_MIN = 400
HALLWAY_Y_MAX = 2000
OPENING_Y = 1520
WALL_HEIGHT = 100
STAIR_X = 1100
STAIR_Y = 1150
STAIR_X2 = 1100
STAIR_Y2 = 1300
STAIR_STEP_COUNT = 30
STAIR_STEP_WIDTH = 100
STAIR_STEP_DEPTH = 20
STAIR_STEP_HEIGHT = 10
TELEPORT_SQUARE_SIZE = 100
TELEPORT_X1 = STAIR_X - 50
TELEPORT_Y1 = STAIR_Y - 50
TELEPORT_X2 = STAIR_X2 - 50
TELEPORT_Y2 = STAIR_Y2 - 50
SIXTH_FLOOR_TELEPORT_X = 50
SIXTH_FLOOR_TELEPORT_Y = 50
TENTH_FLOOR_TELEPORT_X = ARENA_SIZE - 50 - TELEPORT_SQUARE_SIZE
TENTH_FLOOR_TELEPORT_Y = ARENA_SIZE - 50 - TELEPORT_SQUARE_SIZE
RETURN_SIXTH_X = 50
RETURN_SIXTH_Y = 50
COUNTER_X_CENTER = 1000
COUNTER_WIDTH = 600
COUNTER_X_MIN = COUNTER_X_CENTER - COUNTER_WIDTH / 2
COUNTER_X_MAX = COUNTER_X_CENTER + COUNTER_WIDTH / 2
COUNTER_Y_BACK = 50
COUNTER_Y_FRONT = 120
COUNTER_HEIGHT = 50
EAT_SQUARE_SIZE = 200
EAT_X_MIN = COUNTER_X_CENTER - EAT_SQUARE_SIZE / 2
EAT_Y_MIN = COUNTER_Y_FRONT
EAT_X_MAX = COUNTER_X_CENTER + EAT_SQUARE_SIZE / 2
EAT_Y_MAX = COUNTER_Y_FRONT + EAT_SQUARE_SIZE
CLASSROOM_Y_MIN = ARENA_SIZE * 0.3  # 600
CLASSROOM_Y_MAX = ARENA_SIZE  # 2000
OPENING_X_MIN = 900
OPENING_X_MAX = 1100
OPENING_Y = CLASSROOM_Y_MIN
EXAM_SQUARE_X_MIN = 900
EXAM_SQUARE_X_MAX = 1100
EXAM_SQUARE_Y_MIN = CLASSROOM_Y_MIN - 100
EXAM_SQUARE_Y_MAX = CLASSROOM_Y_MIN
TELEPORT_CUBE_HEIGHT = 80
EAT_CUBE_HEIGHT = 80
EXAM_CUBE_HEIGHT = 80

# Minigame constants (6th floor)
NUM_COLORS = 5
NUM_SPHERES = 15
SPHERE_RADIUS = 20
CHOSEN_COLOR = None
COLLECTED_COUNT = 0
minigame_spheres = []  
in_minigame = False
hunger = 10.0
hunger_decrease_rate = 0.001
show_eat_label = False
last_e_press = 0  

# Exam minigame constants (10th floor)
MARK_SIZE = 50
MARK_SPEED = 1
TEACHER_Y = 1800
in_exam = False
exam_score = 0
exam_timer = 10.0
exam_decrease_rate = 0.001
marks = []  # List of [x, y, is_tick]
teacher_position = [100, TEACHER_Y, 30]
teacher_direction = 1  # 1 for right, -1 for left
last_mark_time = 0
show_exam_label = False
exam_completed = False
end_message = ""

# Projectile constants
PROJECTILE_SIZE = 10
PROJECTILE_SPEED = 5
PROJECTILE_LIFETIME = 2.0  # seconds
projectiles = []  # List of [x, y, z, start_time, direction]
last_shoot_time = 0  # For debouncing shooting

# Classroom NPC constants
NUM_CLASSROOM_NPCS = 3
NUM_OUTSIDE_NPCS_10TH = 4
classroom_npcs = []  # List of {'position': [x, y, z], 'direction': 1 or -1, 'body_color': ..., 'head_color': ..., 'legs_color': ...}
outside_npcs_10th = [] 
# 6th floor roaming NPCs
NUM_ROAMING_NPCS_6TH = 8
roaming_npcs_6th = []

# Colors for spheres
COLORS = [
    (1.0, 0.0, 0.0),  # Red
    (0.0, 1.0, 0.0),  # Green
    (0.0, 0.0, 1.0),  # Blue
    (1.0, 1.0, 0.0),  # Yellow
    (1.0, 0.0, 1.0)   # Magenta
]

# Character and camera
character_position = [300, 300, 30]
character_rotation = 0
camera_position = [300, 500, 350]
view_fov = 120
match_terminated = False
move_forward_active = False
move_backward_active = False
movement_velocity = 5
fixed_rotation = None
fixed_move_rotation = None
entered_building = False
entered_main_area = False
has_id_card = False
npcs = []
sixth_floor_npcs = []
current_floor = 1
show_teleport_label = False

def render_label(x, y, z, label, typeface=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glTranslatef(0, 0, z)
    glRasterPos3f(x, 800 - y, z)  # Flip y for correct orientation
    for ch in label:
        glutBitmapCharacter(typeface, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def render_teleport_cube(x, y, size, height, color=(0.8, 0.2, 0.8)):
    glPushMatrix()
    glTranslatef(x + size / 2, y + size / 2, height / 2)
    glColor3f(*color)
    glutSolidCube(size)
    glPopMatrix()

def render_eat_cube(x, y, size, height, color=(1.0, 0.0, 0.0)):
    glPushMatrix()
    glTranslatef(x + size / 2, y + size / 2, height / 2)
    glColor3f(*color)
    glutSolidCube(size)
    glPopMatrix()

def render_exam_cube(x_min, y_min, width, height_cube, color=(0.0, 0.0, 1.0)):
    size = width  # Assuming square
    glPushMatrix()
    glTranslatef(x_min + size / 2, y_min + size / 2, height_cube / 2)
    glColor3f(*color)
    glutSolidCube(size)
    glPopMatrix()

def render_decorations(floor):
    if floor == 1:
        # Trees along the road
        for x in [200, 600, 1000, 1400, 1800]:
            glPushMatrix()
            glTranslatef(x, 100, 50)
            glColor3f(0.3, 0.2, 0.1)  # Brown trunk
            gluCylinder(gluNewQuadric(), 10, 10, 50, 10, 10)
            glTranslatef(0, 0, 50)
            glColor3f(0.0, 0.6, 0.0)  # Green foliage
            glutSolidSphere(30, 15, 15)
            glPopMatrix()
    elif floor == 6:
        # Tables in the cafeteria
        for x in [400, 800, 1200, 1600]:
            for y in [400, 800, 1200]:
                glPushMatrix()
                glTranslatef(x, y, 25)
                glColor3f(0.5, 0.3, 0.1)  # Wooden table
                glScalef(50, 50, 25)
                glutSolidCube(1)
                glPopMatrix()
    elif floor == 10:
        # Desks in the classroom
        for x in [300, 600, 900, 1200, 1500]:
            for y in [800, 1100, 1400, 1700]:
                glPushMatrix()
                glTranslatef(x, y, 25)
                glColor3f(0.4, 0.4, 0.4)  # Gray desks
                glScalef(40, 30, 25)
                glutSolidCube(1)
                glPopMatrix()


def render_sign():
    glPushMatrix()
    glTranslatef(1095, 1275, 325)
    glColor3f(0.8, 0.8, 0.8)
    glBegin(GL_QUADS)
    glVertex3f(5, -200, -50)
    glVertex3f(5, 200, -50)
    glVertex3f(5, 200, 50)
    glVertex3f(5, -200, 50)
    glVertex3f(-5, -200, -50)
    glVertex3f(-5, 200, -50)
    glVertex3f(-5, 200, 50)
    glVertex3f(-5, -200, 50)
    glVertex3f(-5, -200, -50)
    glVertex3f(5, -200, -50)
    glVertex3f(5, -200, 50)
    glVertex3f(-5, -200, 50)
    glVertex3f(-5, 200, -50)
    glVertex3f(5, 200, -50)
    glVertex3f(5, 200, 50)
    glVertex3f(-5, 200, 50)
    glVertex3f(-5, -200, 50)
    glVertex3f(5, -200, 50)
    glVertex3f(5, 200, 50)
    glVertex3f(-5, 200, 50)
    glVertex3f(-5, -200, -50)
    glVertex3f(5, -200, -50)
    glVertex3f(5, 200, -50)
    glVertex3f(-5, 200, -50)
    glEnd()
    glPopMatrix()
    render_sign_lines()

def render_sign_lines():
    glPushMatrix()
    glTranslatef(1090, 1275, 349)
    glColor3f(0, 0, 0)
    glLineWidth(6.0)
    x_plane = 0.0
    per_w = 50
    gap = 15
    height = 90
    z_top = height / 2.0
    z_bot = -height / 2.0
    z_offset = 0
    num_letters = 6
    total_w = num_letters * per_w + (num_letters - 1) * gap
    start_center = -total_w / 2.0 + per_w / 2.0

    def add_line(y1, z1, y2, z2):
        glVertex3f(x_plane, -y1, z1 + z_offset)
        glVertex3f(x_plane, -y2, z2 + z_offset)

    glBegin(GL_LINES)
    c = start_center + 0 * (per_w + gap)
    yL, yR = c - per_w/2, c + per_w/2
    add_line(yL, z_bot, yL, z_top)
    add_line(yR, z_bot, yR, z_top)
    add_line(yL, 0, yR, 0)
    c = start_center + 1 * (per_w + gap)
    yL, yR = c - per_w/2, c + per_w/2
    add_line(yL, z_bot, yL, z_top)
    add_line(yL, z_top, yR, z_top)
    add_line(yL, 0, yL + per_w*0.6, 0)
    add_line(yL, z_bot, yR, z_bot)
    c = start_center + 2 * (per_w + gap)
    y_left, y_right, apex_y = c - per_w/2, c + per_w/2, c
    add_line(y_left, z_bot, apex_y, z_top)
    add_line(y_right, z_bot, apex_y, z_top)
    add_line(c - per_w*0.25, 0, c + per_w*0.25, 0)
    c = start_center + 3 * (per_w + gap)
    y_left, y_right = c - per_w/2, c + per_w/2
    add_line(y_left, z_top, c, z_bot)
    add_line(y_right, z_top, c, z_bot)
    c = start_center + 4 * (per_w + gap)
    yL, yR = c - per_w/2, c + per_w/2
    add_line(yL, z_bot, yL, z_top)
    add_line(yL, z_top, yR, z_top)
    add_line(yL, 0, yL + per_w*0.6, 0)
    add_line(yL, z_bot, yR, z_bot)
    c = start_center + 5 * (per_w + gap)
    yL, yR = c - per_w/2, c + per_w/2
    add_line(yL, z_bot, yL, z_top)
    add_line(yL, z_top, yR, z_bot)
    add_line(yR, z_bot, yR, z_top)
    glEnd()
    glLineWidth(1.0)
    glPopMatrix()

def render_counter():
    glColor3f(0.0, 0.0, 0.0)
    glBegin(GL_QUADS)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glEnd()
    glColor3f(0.0, 0.0, 0.0)
    glLineWidth(3.0)
    glBegin(GL_LINES)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MAX, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, 0)
    glVertex3f(COUNTER_X_MIN, COUNTER_Y_FRONT, COUNTER_HEIGHT)
    glEnd()
    glLineWidth(1.0)

def render_sphere(x, y, color):
    glPushMatrix()
    glTranslatef(x, y, 30)  # Place sphere at character height
    glColor3f(*color)
    gluSphere(gluNewQuadric(), SPHERE_RADIUS, 15, 15)
    glPopMatrix()

def render_mark(x, y, is_tick):
    glPushMatrix()
    glTranslatef(x, y, 30)
    glColor3f(0.0, 1.0, 0.0) if is_tick else glColor3f(1.0, 0.0, 0.0)
    glScalef(1.0, 1.0, 0.5)  # Flatten for visibility
    glutSolidCube(MARK_SIZE)
    glPopMatrix()

def render_projectile(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(0.0, 0.0, 0.0)  # Black projectile
    gluSphere(gluNewQuadric(), PROJECTILE_SIZE, 10, 10)
    glPopMatrix()

def render_teacher():
    glPushMatrix()
    glTranslatef(teacher_position[0], teacher_position[1], teacher_position[2])
    glRotatef(180, 0, 0, 1)  # Face toward classroom (negative y)
    glTranslatef(-3, 0, 10)
    glScalef(0.7, 0.7, 1.4)
    glColor3f(0.2, 0.2, 0.2)  # Dark color for teacher
    glutSolidCube(40)
    glPushMatrix()
    glTranslatef(0, 0, 30)
    glColor3f(1.0, 0.8, 0.6)
    gluSphere(gluNewQuadric(), 12, 15, 15)
    glPopMatrix()
    glPopMatrix()

def init_minigame():
    global CHOSEN_COLOR, COLLECTED_COUNT, minigame_spheres
    CHOSEN_COLOR = None
    COLLECTED_COUNT = 0
    minigame_spheres = []
    for i in range(NUM_SPHERES):
        while True:
            x = random.uniform(30, ARENA_SIZE - 30)
            y = random.uniform(30, ARENA_SIZE - 30)
            if not (COUNTER_X_MIN < x < COUNTER_X_MAX and COUNTER_Y_BACK < y < COUNTER_Y_FRONT) and \
               not (x < 30 or x > ARENA_SIZE - 30 or y < 30 or y > ARENA_SIZE - 30):
                break
        color = COLORS[random.randint(0, NUM_COLORS - 1)]
        minigame_spheres.append([x, y, color])
    print(f"Minigame initialized: spawned {len(minigame_spheres)} spheres")

def init_exam():
    global in_exam, exam_score, exam_timer, marks, teacher_position, teacher_direction, last_mark_time, classroom_npcs
    in_exam = True
    exam_score = 0
    exam_timer = 10.0
    marks = []
    teacher_position = [100, TEACHER_Y, 30]
    teacher_direction = 1
    last_mark_time = time.time()
    character_position[0] = 1000
    character_position[1] = 1200
    character_position[2] = 30
    # Initialize classroom NPCs
    classroom_npcs = []
    for i in range(NUM_CLASSROOM_NPCS):
        x = random.uniform(30, ARENA_SIZE - 30)
        y = random.uniform(CLASSROOM_Y_MIN + 100, CLASSROOM_Y_MAX - 100)
        pos = [x, y, 30]
        direction = random.choice([1, -1])
        body_c = [random.random(), random.random(), random.random()]
        head_c = [random.random(), random.random(), random.random()]
        legs_c = [random.random(), random.random(), random.random()]
        classroom_npcs.append({'position': pos, 'direction': direction, 'body_color': body_c, 'head_color': head_c, 'legs_color': legs_c})
    print(f"Exam initialized: player at (1000, 1200, 30), spawned {NUM_CLASSROOM_NPCS} classroom NPCs")

def keyboard_special(key, x, y):
    if (in_minigame or in_exam) and key == GLUT_KEY_ESCAPE:
        if in_minigame:
            print("ESC pressed, exiting minigame")
            exit_minigame()
        elif in_exam:
            print("ESC pressed, exiting exam")
            exit_exam()
    else:
        process_special_key(key, x, y)

def exit_minigame(success=False):
    global in_minigame, hunger, minigame_spheres, CHOSEN_COLOR, COLLECTED_COUNT
    in_minigame = False
    minigame_spheres = []
    CHOSEN_COLOR = None
    COLLECTED_COUNT = 0
    if success:
        hunger = 10.0
        print(f"Minigame completed successfully: hunger={hunger}")
    else:
        print("Minigame exited without completion")
    glutPostRedisplay()

def exit_exam(success=False):
    global in_exam, exam_score, exam_timer, marks, match_terminated, character_position, projectiles, classroom_npcs, exam_completed, end_message
    in_exam = False
    marks = []
    exam_score = 0
    exam_timer = 10.0
    projectiles = []
    classroom_npcs = []
    character_position[0] = 1000
    character_position[1] = CLASSROOM_Y_MIN - 50
    character_position[2] = 30
    exam_completed = True
    if success:
        if exam_score == 5:
            end_message = "TRY HARDER BUDDY YOU BARELY PASSED"
        elif 6 <= exam_score <= 8:
            end_message = "AWW ALMOST GOT CG 4"
        elif 9 <= exam_score <= 10:
            end_message = "DONT BE A TRYHARD,ENJOY LIFE!!CG4"
        else:
            end_message = "YOU FAILED!"
        print("Exam FAILED: returning to walking area")
    else:
        end_message = "FAILED! TRY AGAIN"
        print("Exam failed: returning to walking area")
    glutPostRedisplay()

def enter_minigame():
    global in_minigame
    in_minigame = True
    init_minigame()
    print("Entered minigame")
    glutPostRedisplay()

def enter_exam():
    global in_exam
    init_exam()
    print("Entered exam")
    glutPostRedisplay()

def terminate_match():
    global match_terminated
    if not in_minigame and not in_exam:
        match_terminated = True
        print("Match terminated due to starvation")
    elif in_exam and exam_score < 0:
        match_terminated = True
        print("Match terminated due to exam failure")

def reset_match():
    global character_position, character_rotation, match_terminated, fixed_rotation, move_forward_active, move_backward_active, fixed_move_rotation, entered_building, entered_main_area, has_id_card, npcs, sixth_floor_npcs, current_floor, show_teleport_label, hunger, show_eat_label, in_minigame, minigame_spheres, CHOSEN_COLOR, COLLECTED_COUNT, in_exam, exam_score, exam_timer, marks, teacher_position, show_exam_label, projectiles, classroom_npcs, roaming_npcs_6th, exam_completed, end_message
    character_position = [random.uniform(30, ARENA_SIZE - 30), random.uniform(30, ROAD_HEIGHT - 30), 30]
    character_rotation = 0
    match_terminated = False
    fixed_rotation = None
    move_forward_active = False
    move_backward_active = False
    fixed_move_rotation = None
    entered_building = False
    entered_main_area = False
    has_id_card = random.uniform(0, 1) < 0.8
    current_floor = 1
    show_teleport_label = False
    hunger = 10.0
    show_eat_label = False
    in_minigame = False
    minigame_spheres = []
    CHOSEN_COLOR = None
    COLLECTED_COUNT = 0
    in_exam = False
    exam_score = 0
    exam_timer = 10.0
    marks = []
    teacher_position = [100, TEACHER_Y, 30]
    show_exam_label = False
    projectiles = []
    classroom_npcs = []
    exam_completed = False
    end_message = ""
    npcs = []
    sixth_floor_npcs = []
    roaming_npcs_6th = []
    outside_npcs_10th = []
    for _ in range(10):
        while True:
            x = random.uniform(HALLWAY_X_MAX + 30, ARENA_SIZE - 30)
            y = random.uniform(HALLWAY_Y_MIN + 30, HALLWAY_Y_MAX - 30)
            if not (1100 <= x <= 1700 and (1150 <= y <= 1250 or 1300 <= y <= 1400)):
                break
        pos = [x, y, 30]
        rot = random.uniform(0, 360)
        body_c = [random.random(), random.random(), random.random()]
        head_c = [random.random(), random.random(), random.random()]
        legs_c = [random.random(), random.random(), random.random()]
        npcs.append({'position': pos, 'rotation': rot, 'body_color': body_c, 'head_color': head_c, 'legs_color': legs_c})
    for _ in range(2):
        x = random.uniform(COUNTER_X_MIN + 20, COUNTER_X_MAX - 20)
        y = random.uniform(20, COUNTER_Y_BACK - 20)
        pos = [x, y, 30]
        rot = random.uniform(0, 360)
        body_c = [random.random(), random.random(), random.random()]
        head_c = [random.random(), random.random(), random.random()]
        legs_c = [random.random(), random.random(), random.random()]
        sixth_floor_npcs.append({'position': pos, 'rotation': rot, 'body_color': body_c, 'head_color': head_c, 'legs_color': legs_c})
    # Initialize roaming NPCs on 6th floor
    for _ in range(NUM_ROAMING_NPCS_6TH):
        while True:
            x = random.uniform(30, ARENA_SIZE - 30)
            y = random.uniform(30, ARENA_SIZE - 30)
            if not (COUNTER_X_MIN < x < COUNTER_X_MAX and COUNTER_Y_BACK < y < COUNTER_Y_FRONT):
                break
        pos = [x, y, 30]
        rot = random.uniform(0, 360)
        body_c = [random.random(), random.random(), random.random()]
        head_c = [random.random(), random.random(), random.random()]
        legs_c = [random.random(), random.random(), random.random()]
        roaming_npcs_6th.append({'position': pos, 'rotation': rot, 'body_color': body_c, 'head_color': head_c, 'legs_color': legs_c})
    for _ in range(NUM_OUTSIDE_NPCS_10TH):
        x = random.uniform(30, ARENA_SIZE - 30)
        y = random.uniform(30, CLASSROOM_Y_MIN - 30)
        pos = [x, y, 30]
        rot = random.uniform(0, 360)
        body_c = [random.random(), random.random(), random.random()]
        head_c = [random.random(), random.random(), random.random()]
        legs_c = [random.random(), random.random(), random.random()]
        outside_npcs_10th.append({'position': pos, 'rotation': rot, 'body_color': body_c, 'head_color': head_c, 'legs_color': legs_c})
    print('Match Initialized')

def render_character_body():
    glScalef(0.7, 0.7, 1.4)
    glColor3f(0.5, 0.9, 0.2)
    glutSolidCube(40)

def render_character_head():
    glPushMatrix()
    glTranslatef(0, 0, 30)
    glColor3f(1, 1, 1)
    gluSphere(gluNewQuadric(), 12, 15, 15)
    glPopMatrix()

def render_character_arms():
    glPushMatrix()
    glTranslatef(10, 15, 0)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.99, 0.77, 0.6)
    gluCylinder(gluNewQuadric(), 10, 2, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(10, -15, 0)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.99, 0.77, 0.6)
    gluCylinder(gluNewQuadric(), 10, 2, 30, 10, 10)
    glPopMatrix()

def render_character_legs():
    glPushMatrix()
    glTranslatef(0, 15, -10)
    glColor3f(0, 0, 1)
    glRotatef(180, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 10, 3, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, -15, -10)
    glColor3f(0, 0, 1)
    glRotatef(180, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 10, 3, 30, 10, 10)
    glPopMatrix()

def render_npc_body(body_color):
    glScalef(0.7, 0.7, 1.4)
    glColor3f(*body_color)
    glutSolidCube(40)

def render_npc_head(head_color):
    glPushMatrix()
    glTranslatef(0, 0, 30)
    glColor3f(*head_color)
    gluSphere(gluNewQuadric(), 12, 15, 15)
    glPopMatrix()

def render_npc_arms(arm_color):
    glPushMatrix()
    glTranslatef(10, 15, 0)
    glRotatef(90, 0, 1, 0)
    glColor3f(*arm_color)
    gluCylinder(gluNewQuadric(), 10, 2, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(10, -15, 0)
    glRotatef(90, 0, 1, 0)
    glColor3f(*arm_color)
    gluCylinder(gluNewQuadric(), 10, 2, 30, 10, 10)
    glPopMatrix()

def render_npc_legs(legs_color):
    glPushMatrix()
    glTranslatef(0, 15, -10)
    glColor3f(*legs_color)
    glRotatef(180, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 10, 3, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, -15, -10)
    glColor3f(*legs_color)
    glRotatef(180, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 10, 3, 30, 10, 10)
    glPopMatrix()

def render_classroom_npc(npc):
    glPushMatrix()
    glTranslatef(npc['position'][0], npc['position'][1], npc['position'][2])
    glRotatef(180, 0, 0, 1)  # Face toward classroom like teacher
    glTranslatef(-3, 0, 10)
    render_npc_body(npc['body_color'])
    render_npc_head(npc['head_color'])
    render_npc_arms(npc['body_color'])
    render_npc_legs(npc['legs_color'])
    glPopMatrix()

def render_outside_npc(npc):
    glPushMatrix()
    glTranslatef(npc['position'][0], npc['position'][1], npc['position'][2])
    glRotatef(npc['rotation'], 0, 0, 1)
    glTranslatef(-3, 0, 10)
    render_npc_body(npc['body_color'])
    render_npc_head(npc['head_color'])
    render_npc_arms(npc['body_color'])
    render_npc_legs(npc['legs_color'])
    glPopMatrix()

def render_id_card():
    if has_id_card:
        glPushMatrix()
        z_offset = 70 + 5 * math.sin(glutGet(GLUT_ELAPSED_TIME) / 500.0)
        glTranslatef(character_position[0], character_position[1], character_position[2] + z_offset)
        glColor3f(0.5, 0.7, 1.0)
        glBegin(GL_QUADS)
        glVertex3f(-10, -5, 1)
        glVertex3f(10, -5, 1)
        glVertex3f(10, 5, 1)
        glVertex3f(-10, 5, 1)
        glVertex3f(-10, -5, -1)
        glVertex3f(10, -5, -1)
        glVertex3f(10, 5, -1)
        glVertex3f(-10, 5, -1)
        glVertex3f(-10, -5, -1)
        glVertex3f(-10, -5, 1)
        glVertex3f(-10, 5, 1)
        glVertex3f(-10, 5, -1)
        glVertex3f(10, -5, -1)
        glVertex3f(10, -5, 1)
        glVertex3f(10, 5, 1)
        glVertex3f(10, 5, -1)
        glVertex3f(-10, 5, -1)
        glVertex3f(10, 5, -1)
        glVertex3f(10, 5, 1)
        glVertex3f(-10, 5, 1)
        glVertex3f(-10, -5, -1)
        glVertex3f(10, -5, -1)
        glVertex3f(10, -5, 1)
        glVertex3f(-10, -5, 1)
        glEnd()
        glPopMatrix()

def render_character():
    glPushMatrix()
    glTranslatef(character_position[0], character_position[1], character_position[2])
    if match_terminated:
        glRotatef(270, 0, 1, 0)
    else:
        glRotatef(character_rotation, 0, 0, 1)
    glTranslatef(-3, 0, 10)
    render_character_body()
    render_character_head()
    render_character_arms()
    render_character_legs()
    glPopMatrix()
    render_id_card()

def render_npc(npc):
    glPushMatrix()
    glTranslatef(npc['position'][0], npc['position'][1], npc['position'][2])
    glRotatef(npc['rotation'], 0, 0, 1)
    glTranslatef(-3, 0, 10)
    render_npc_body(npc['body_color'])
    render_npc_head(npc['head_color'])
    render_npc_arms(npc['body_color'])
    render_npc_legs(npc['legs_color'])
    glPopMatrix()

def render_staircase(x_base_start, y_base_start):
    glColor3f(0.0, 0.0, 1.0)
    for step in range(STAIR_STEP_COUNT):
        x_base = x_base_start + step * STAIR_STEP_DEPTH
        y_base = y_base_start
        z_base = step * STAIR_STEP_HEIGHT
        glBegin(GL_QUADS)
        glVertex3f(x_base, y_base, z_base)
        glVertex3f(x_base, y_base + STAIR_STEP_WIDTH, z_base)
        glVertex3f(x_base, y_base + STAIR_STEP_WIDTH, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base + STAIR_STEP_WIDTH, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base + STAIR_STEP_WIDTH, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base + STAIR_STEP_WIDTH, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base + STAIR_STEP_WIDTH, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base + STAIR_STEP_WIDTH, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base + STAIR_STEP_WIDTH, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base + STAIR_STEP_WIDTH, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base + STAIR_STEP_WIDTH, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base, z_base + STAIR_STEP_HEIGHT)
        glVertex3f(x_base, y_base, z_base)
        glVertex3f(x_base, y_base + STAIR_STEP_WIDTH, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base + STAIR_STEP_WIDTH, z_base)
        glVertex3f(x_base + STAIR_STEP_DEPTH, y_base, z_base)
        glEnd()

def render_arena():
    if current_floor == 1:
        glColor3f(0.5, 0.5, 0.5)
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, ROAD_HEIGHT, 0)
        glVertex3f(0, ROAD_HEIGHT, 0)
        glEnd()
        glColor3f(0.6, 0.4, 0.2)
        glBegin(GL_QUADS)
        glVertex3f(0, HALLWAY_Y_MIN, 0)
        glVertex3f(HALLWAY_X_MAX, HALLWAY_Y_MIN, 0)
        glVertex3f(HALLWAY_X_MAX, HALLWAY_Y_MAX, 0)
        glVertex3f(0, HALLWAY_Y_MAX, 0)
        glEnd()
        glColor3f(0.6, 0.8, 0.6)
        glBegin(GL_QUADS)
        glVertex3f(HALLWAY_X_MAX, HALLWAY_Y_MIN, 0)
        glVertex3f(ARENA_SIZE, HALLWAY_Y_MIN, 0)
        glVertex3f(ARENA_SIZE, HALLWAY_Y_MAX, 0)
        glVertex3f(HALLWAY_X_MAX, HALLWAY_Y_MAX, 0)
        glEnd()
        glColor3f(1.0, 1.0, 0.0)
        glBegin(GL_QUADS)
        glVertex3f(DOOR_X_MIN, ROAD_HEIGHT - 5, 0)
        glVertex3f(DOOR_X_MAX, ROAD_HEIGHT - 5, 0)
        glVertex3f(DOOR_X_MAX, ROAD_HEIGHT + 5, 0)
        glVertex3f(DOOR_X_MIN, ROAD_HEIGHT + 5, 0)
        glEnd()
        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(0, HALLWAY_Y_MIN, 0)
        glVertex3f(0, HALLWAY_Y_MAX, 0)
        glVertex3f(0, HALLWAY_Y_MAX, WALL_HEIGHT)
        glVertex3f(0, HALLWAY_Y_MIN, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(HALLWAY_X_MAX, HALLWAY_Y_MIN, 0)
        glVertex3f(HALLWAY_X_MAX, OPENING_Y, 0)
        glVertex3f(HALLWAY_X_MAX, OPENING_Y, WALL_HEIGHT)
        glVertex3f(HALLWAY_X_MAX, HALLWAY_Y_MIN, WALL_HEIGHT)
        glEnd()
        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(0, ROAD_HEIGHT, 0)
        glVertex3f(DOOR_X_MIN, ROAD_HEIGHT, 0)
        glVertex3f(DOOR_X_MIN, ROAD_HEIGHT, WALL_HEIGHT)
        glVertex3f(0, ROAD_HEIGHT, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(DOOR_X_MAX, ROAD_HEIGHT, 0)
        glVertex3f(ARENA_SIZE, ROAD_HEIGHT, 0)
        glVertex3f(ARENA_SIZE, ROAD_HEIGHT, WALL_HEIGHT)
        glVertex3f(DOOR_X_MAX, ROAD_HEIGHT, WALL_HEIGHT)
        glEnd()
        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(0, ROAD_HEIGHT, 0)
        glVertex3f(0, ROAD_HEIGHT, WALL_HEIGHT)
        glVertex3f(0, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(ARENA_SIZE, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, 0, WALL_HEIGHT)
        glVertex3f(0, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(0, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(0, ARENA_SIZE, WALL_HEIGHT)
        glEnd()
        # Render teleport cubes instead of quads
        render_teleport_cube(TELEPORT_X1, TELEPORT_Y1, TELEPORT_SQUARE_SIZE, TELEPORT_CUBE_HEIGHT)
        render_teleport_cube(TELEPORT_X2, TELEPORT_Y2, TELEPORT_SQUARE_SIZE, TELEPORT_CUBE_HEIGHT)
        render_staircase(STAIR_X, STAIR_Y)
        render_staircase(STAIR_X2, STAIR_Y2)
        render_sign()
        render_decorations(1)
    elif current_floor == 6:
        glColor3f(0.2, 0.2, 0.8)
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(0, ARENA_SIZE, 0)
        glEnd()
        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(0, ARENA_SIZE, 0)
        glVertex3f(0, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(0, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(ARENA_SIZE, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, 0, WALL_HEIGHT)
        glVertex3f(0, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(0, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(0, ARENA_SIZE, WALL_HEIGHT)
        glEnd()
        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(COUNTER_X_MIN, 0, 0)
        glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, 0)
        glVertex3f(COUNTER_X_MIN, COUNTER_Y_BACK, WALL_HEIGHT)
        glVertex3f(COUNTER_X_MIN, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(COUNTER_X_MAX, 0, 0)
        glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, 0)
        glVertex3f(COUNTER_X_MAX, COUNTER_Y_BACK, WALL_HEIGHT)
        glVertex3f(COUNTER_X_MAX, 0, WALL_HEIGHT)
        glEnd()
        render_counter()
        # Render eat cube
        render_eat_cube(EAT_X_MIN, EAT_Y_MIN, EAT_SQUARE_SIZE, EAT_CUBE_HEIGHT)
        # Render teleport cubes
        render_teleport_cube(SIXTH_FLOOR_TELEPORT_X, SIXTH_FLOOR_TELEPORT_Y, TELEPORT_SQUARE_SIZE, TELEPORT_CUBE_HEIGHT)
        render_teleport_cube(TENTH_FLOOR_TELEPORT_X, TENTH_FLOOR_TELEPORT_Y, TELEPORT_SQUARE_SIZE, TELEPORT_CUBE_HEIGHT)
        render_decorations(6)
    else:  # current_floor == 10
        # Walking area (0 to 600)
        glColor3f(0.4, 0.4, 0.4)  # Gray
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, CLASSROOM_Y_MIN, 0)
        glVertex3f(0, CLASSROOM_Y_MIN, 0)
        glEnd()
        # Classroom (600 to 2000)
        glColor3f(0.8, 0.8, 0.8)  # Light gray
        glBegin(GL_QUADS)
        glVertex3f(0, CLASSROOM_Y_MIN, 0)
        glVertex3f(ARENA_SIZE, CLASSROOM_Y_MIN, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(0, ARENA_SIZE, 0)
        glEnd()
        # Walls
        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(0, ARENA_SIZE, 0)
        glVertex3f(0, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(0, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(ARENA_SIZE, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(0, 0, 0)
        glVertex3f(ARENA_SIZE, 0, 0)
        glVertex3f(ARENA_SIZE, 0, WALL_HEIGHT)
        glVertex3f(0, 0, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(0, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
        glVertex3f(ARENA_SIZE, ARENA_SIZE, WALL_HEIGHT)
        glVertex3f(0, ARENA_SIZE, WALL_HEIGHT)
        glEnd()
        # Classroom walls (except opening)
        glBegin(GL_QUADS)
        glVertex3f(0, CLASSROOM_Y_MIN, 0)
        glVertex3f(OPENING_X_MIN, CLASSROOM_Y_MIN, 0)
        glVertex3f(OPENING_X_MIN, CLASSROOM_Y_MIN, WALL_HEIGHT)
        glVertex3f(0, CLASSROOM_Y_MIN, WALL_HEIGHT)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(OPENING_X_MAX, CLASSROOM_Y_MIN, 0)
        glVertex3f(ARENA_SIZE, CLASSROOM_Y_MIN, 0)
        glVertex3f(ARENA_SIZE, CLASSROOM_Y_MIN, WALL_HEIGHT)
        glVertex3f(OPENING_X_MAX, CLASSROOM_Y_MIN, WALL_HEIGHT)
        glEnd()
        # Render teleport cube
        render_teleport_cube(RETURN_SIXTH_X, RETURN_SIXTH_Y, TELEPORT_SQUARE_SIZE, TELEPORT_CUBE_HEIGHT)
        # Render exam cube
        exam_width = EXAM_SQUARE_X_MAX - EXAM_SQUARE_X_MIN
        render_exam_cube(EXAM_SQUARE_X_MIN, EXAM_SQUARE_Y_MIN, exam_width, EXAM_CUBE_HEIGHT)
        render_decorations(10)




def process_key_press(key, x, y):
    global move_forward_active, move_backward_active, character_rotation, match_terminated, current_floor, entered_building, entered_main_area, character_position, show_eat_label, last_e_press, show_exam_label, projectiles, last_shoot_time, exam_completed, hunger, has_id_card
    turn_speed = 5
    if key == b'w' and not match_terminated:
        move_forward_active = True
    if key == b's' and not match_terminated:
        move_backward_active = True
    if key == b'a' and not match_terminated:
        character_rotation = (character_rotation + turn_speed) % 360
    if key == b'd' and not match_terminated:
        character_rotation = (character_rotation - turn_speed) % 360
    if key == b'r':
        if match_terminated or (not in_minigame and not in_exam):
            character_position = [random.uniform(30, ARENA_SIZE - 30), random.uniform(30, ROAD_HEIGHT - 30), 30]
            character_rotation = 0
            match_terminated = False
            hunger = 10.0
            has_id_card = random.uniform(0, 1) < 0.8
            current_floor = 1
            entered_building = False
            entered_main_area = False
            exam_completed = False
            end_message = ""
            print("R pressed: Reset to random position on 1st floor road")
        elif in_exam:
            print("R pressed, exiting exam")
            exit_exam()
        elif exam_completed:
            exam_completed = False
            end_message = ""
            print("Cleared exam message")
    if key == b'e' and not match_terminated:
        current_time = time.time()
        if current_time - last_e_press < 0.5:  # Debounce 'E' key
            return
        last_e_press = current_time
        if current_floor == 1:
            if ((TELEPORT_X1 <= character_position[0] <= TELEPORT_X1 + TELEPORT_SQUARE_SIZE and
                 TELEPORT_Y1 <= character_position[1] <= TELEPORT_Y1 + TELEPORT_SQUARE_SIZE) or
                (TELEPORT_X2 <= character_position[0] <= TELEPORT_X2 + TELEPORT_SQUARE_SIZE and
                 TELEPORT_Y2 <= character_position[1] <= TELEPORT_Y2 + TELEPORT_SQUARE_SIZE)):
                current_floor = 6
                character_position = [SIXTH_FLOOR_TELEPORT_X + TELEPORT_SQUARE_SIZE / 2,
                                     SIXTH_FLOOR_TELEPORT_Y + TELEPORT_SQUARE_SIZE / 2, 30]
                entered_building = False
                entered_main_area = False
                print(f"Teleported to 6th floor: position={character_position}")
        elif current_floor == 6:
            if (SIXTH_FLOOR_TELEPORT_X <= character_position[0] <= SIXTH_FLOOR_TELEPORT_X + TELEPORT_SQUARE_SIZE and
                SIXTH_FLOOR_TELEPORT_Y <= character_position[1] <= SIXTH_FLOOR_TELEPORT_Y + TELEPORT_SQUARE_SIZE):
                current_floor = 1
                character_position = [300, 300, 30]
                entered_building = False
                entered_main_area = False
                print(f"Teleported to 1st floor: position={character_position}")
            elif (TENTH_FLOOR_TELEPORT_X <= character_position[0] <= TENTH_FLOOR_TELEPORT_X + TELEPORT_SQUARE_SIZE and
                  TENTH_FLOOR_TELEPORT_Y <= character_position[1] <= TENTH_FLOOR_TELEPORT_Y + TELEPORT_SQUARE_SIZE):
                current_floor = 10
                character_position = [RETURN_SIXTH_X + TELEPORT_SQUARE_SIZE / 2,
                                     RETURN_SIXTH_Y + TELEPORT_SQUARE_SIZE / 2, 30]
                print(f"Teleported to 10th floor: position={character_position}")
            elif show_eat_label and not in_minigame:
                enter_minigame()
        elif current_floor == 10:
            if (RETURN_SIXTH_X <= character_position[0] <= RETURN_SIXTH_X + TELEPORT_SQUARE_SIZE and
                RETURN_SIXTH_Y <= character_position[1] <= RETURN_SIXTH_Y + TELEPORT_SQUARE_SIZE):
                current_floor = 6
                character_position = [SIXTH_FLOOR_TELEPORT_X + TELEPORT_SQUARE_SIZE / 2,
                                     SIXTH_FLOOR_TELEPORT_Y + TELEPORT_SQUARE_SIZE / 2, 30]
                print(f"Teleported to 6th floor: position={character_position}")
            elif show_exam_label and not in_exam:
                enter_exam()
    if key == b'f' and not match_terminated and current_floor == 10 and in_exam:
        current_time = time.time()
        if current_time - last_shoot_time < 0.5:  # Debounce shooting
            return
        last_shoot_time = current_time
        angle_rad = math.radians(character_rotation)
        proj_x = character_position[0]
        proj_y = character_position[1]
        proj_z = character_position[2]
        projectiles.append([proj_x, proj_y, proj_z, current_time, [math.cos(angle_rad), math.sin(angle_rad)]])
        print(f"Shot projectile from ({proj_x:.1f}, {proj_y:.1f}, {proj_z:.1f})")
    glutPostRedisplay()


def process_key_release(key, x, y):
    global move_forward_active, move_backward_active, fixed_move_rotation
    if key == b'w':
        move_forward_active = False
        fixed_move_rotation = None
    if key == b's':
        move_backward_active = False
        fixed_move_rotation = None
    glutPostRedisplay()

# def process_special_key(key, x, y):
#     global camera_position
#     if key == GLUT_KEY_LEFT:
#         camera_position[0] -= 2
#     elif key == GLUT_KEY_RIGHT:
#         camera_position[0] += 2
#     elif key == GLUT_KEY_UP:
#         camera_position[1] += 2
#     elif key == GLUT_KEY_DOWN:
#         camera_position[1] -= 2
#     glutPostRedisplay()

def configure_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(view_fov, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    angle_rad = math.radians(character_rotation)
    offset_x = -200 * math.cos(angle_rad)
    offset_y = -200 * math.sin(angle_rad)
    cx = character_position[0] + offset_x
    cy = character_position[1] + offset_y
    cz = character_position[2] + 200
    gluLookAt(cx, cy, cz, character_position[0], character_position[1], character_position[2], 0, 0, 1)

def update_game_state():
    global hunger, entered_building, entered_main_area, show_teleport_label, show_eat_label, CHOSEN_COLOR, COLLECTED_COUNT, minigame_spheres, show_exam_label, exam_score, exam_timer, marks, teacher_position, teacher_direction, last_mark_time, projectiles, classroom_npcs
    if current_floor != 10 and not in_minigame:  # No hunger on 10th floor or during minigame
        hunger = max(0, hunger - hunger_decrease_rate)
        if hunger <= 0:
            terminate_match()
    if in_exam:
        exam_timer = max(0, exam_timer - exam_decrease_rate)
    if not match_terminated:
        ox, oy, oz = character_position
        new_x, new_y = ox, oy
        if move_forward_active:
            angle_rad = math.radians(character_rotation)
            new_x += movement_velocity * math.cos(angle_rad)
            new_y += movement_velocity * math.sin(angle_rad)
        if move_backward_active:
            angle_rad = math.radians(character_rotation)
            new_x -= movement_velocity * math.cos(angle_rad)
            new_y -= movement_velocity * math.sin(angle_rad)
        
        new_x = max(30, min(new_x, ARENA_SIZE - 30))
        new_y = max(30, min(new_y, ARENA_SIZE - 30))

        if current_floor == 1:
            if not entered_building:
                if new_y >= ROAD_HEIGHT:
                    if DOOR_X_MIN <= new_x <= DOOR_X_MAX and has_id_card:
                        entered_building = True
                    else:
                        new_y = ROAD_HEIGHT - 1
            elif entered_building and not entered_main_area:
                if new_y >= OPENING_Y:
                    if new_x > HALLWAY_X_MAX:
                        entered_main_area = True
                    else:
                        new_x = min(new_x, HALLWAY_X_MAX)
                new_x = max(30, new_x)
                if new_y < ROAD_HEIGHT:
                    if not (DOOR_X_MIN <= new_x <= DOOR_X_MAX and has_id_card):
                        new_y = ROAD_HEIGHT
                    else:
                        entered_building = False
            else:
                if new_y < ROAD_HEIGHT:
                    if not (DOOR_X_MIN <= new_x <= DOOR_X_MAX and has_id_card):
                        new_y = ROAD_HEIGHT
                    else:
                        entered_building = False
                        entered_main_area = False
                elif new_x <= HALLWAY_X_MAX and new_y < OPENING_Y:
                    new_x = HALLWAY_X_MAX + 1
                if (1100 <= new_x <= 1700 and (1150 <= new_y <= 1250 or 1300 <= new_y <= 1400)):
                    new_x, new_y = ox, oy
            show_teleport_label = (
                (TELEPORT_X1 <= new_x <= TELEPORT_X1 + TELEPORT_SQUARE_SIZE and
                 TELEPORT_Y1 <= new_y <= TELEPORT_Y1 + TELEPORT_SQUARE_SIZE) or
                (TELEPORT_X2 <= new_x <= TELEPORT_X2 + TELEPORT_SQUARE_SIZE and
                 TELEPORT_Y2 <= new_y <= TELEPORT_Y2 + TELEPORT_SQUARE_SIZE)
            )
        elif current_floor == 6:
            if ((new_x <= COUNTER_X_MIN and ox > COUNTER_X_MIN and 0 <= new_y <= COUNTER_Y_BACK) or
                (new_x >= COUNTER_X_MAX and ox < COUNTER_X_MAX and 0 <= new_y <= COUNTER_Y_BACK)):
                new_x = ox
            if (COUNTER_X_MIN < new_x < COUNTER_X_MAX and COUNTER_Y_BACK < new_y < COUNTER_Y_FRONT):
                new_x, new_y = ox, oy
            show_eat_label = (EAT_X_MIN <= new_x <= EAT_X_MAX and EAT_Y_MIN <= new_y <= EAT_Y_MAX)
            show_teleport_label = (
                (SIXTH_FLOOR_TELEPORT_X <= new_x <= SIXTH_FLOOR_TELEPORT_X + TELEPORT_SQUARE_SIZE and
                 SIXTH_FLOOR_TELEPORT_Y <= new_y <= SIXTH_FLOOR_TELEPORT_Y + TELEPORT_SQUARE_SIZE) or
                (TENTH_FLOOR_TELEPORT_X <= new_x <= TENTH_FLOOR_TELEPORT_X + TELEPORT_SQUARE_SIZE and
                 TENTH_FLOOR_TELEPORT_Y <= new_y <= TENTH_FLOOR_TELEPORT_Y + TELEPORT_SQUARE_SIZE)
            )
            if in_minigame:
                # Player collection
                i = 0
                while i < len(minigame_spheres):
                    sx, sy, color = minigame_spheres[i]
                    dist = math.sqrt((character_position[0] - sx)**2 + (character_position[1] - sy)**2)
                    if dist < SPHERE_RADIUS + 20:
                        if CHOSEN_COLOR is None:
                            CHOSEN_COLOR = color
                            COLLECTED_COUNT = 1
                            print(f"Collected first sphere of color {COLORS.index(color)} at ({sx:.1f}, {sy:.1f})")
                        elif color == CHOSEN_COLOR:
                            COLLECTED_COUNT += 1
                            print(f"Collected sphere {COLLECTED_COUNT} of color {COLORS.index(color)} at ({sx:.1f}, {sy:.1f})")
                        else:
                            print(f"Ignored sphere of different color at ({sx:.1f}, {sy:.1f})")
                        minigame_spheres.pop(i)
                        if COLLECTED_COUNT >= 3:
                            exit_minigame(success=True)
                            break
                    else:
                        i += 1
                # Roaming NPCs collection
                for npc in roaming_npcs_6th:
                    j = 0
                    while j < len(minigame_spheres):
                        sx, sy, _ = minigame_spheres[j]
                        dist = math.sqrt((npc['position'][0] - sx)**2 + (npc['position'][1] - sy)**2)
                        if dist < SPHERE_RADIUS + 20:
                            print(f"Roaming NPC collected sphere at ({sx:.1f}, {sy:.1f})")
                            minigame_spheres.pop(j)
                        else:
                            j += 1
                # Move roaming NPCs
                for npc in roaming_npcs_6th:
                    if random.random() < 0.01:
                        npc['rotation'] = random.uniform(0, 360)
                    angle_rad = math.radians(npc['rotation'])
                    dx = 0.5 * math.cos(angle_rad)  # Slower speed
                    dy = 0.5 * math.sin(angle_rad)
                    new_npc_x = npc['position'][0] + dx
                    new_npc_y = npc['position'][1] + dy
                    new_npc_x = max(30, min(new_npc_x, ARENA_SIZE - 30))
                    new_npc_y = max(30, min(new_npc_y, ARENA_SIZE - 30))
                    if COUNTER_X_MIN < new_npc_x < COUNTER_X_MAX and COUNTER_Y_BACK < new_npc_y < COUNTER_Y_FRONT:
                        new_npc_x = npc['position'][0]
                        new_npc_y = npc['position'][1]
                    npc['position'][0] = new_npc_x
                    npc['position'][1] = new_npc_y
        else:  # current_floor == 10
            if not in_exam:
                if new_y >= CLASSROOM_Y_MIN and not (OPENING_X_MIN <= new_x <= OPENING_X_MAX):
                    new_y = CLASSROOM_Y_MIN - 1
                show_exam_label = (EXAM_SQUARE_X_MIN <= new_x <= EXAM_SQUARE_X_MAX and
                                   EXAM_SQUARE_Y_MIN <= new_y <= EXAM_SQUARE_Y_MAX)
                show_teleport_label = (RETURN_SIXTH_X <= new_x <= RETURN_SIXTH_X + TELEPORT_SQUARE_SIZE and
                                       RETURN_SIXTH_Y <= new_y <= RETURN_SIXTH_Y + TELEPORT_SQUARE_SIZE)
            else:
                new_x = max(30, min(new_x, ARENA_SIZE - 30))
                new_y = max(CLASSROOM_Y_MIN + 30, min(new_y, CLASSROOM_Y_MAX - 30))
                # Check win/lose conditions
                if exam_score >= 10:
                    exit_exam(success=True)
                if exam_timer <= 0:
                    if exam_score >= 5:
                        exit_exam(success=True)
                    else:
                        exit_exam(success=False)
                # Teacher movement
                teacher_position[0] += teacher_direction * 0.5
                if teacher_position[0] > ARENA_SIZE - 30:
                    teacher_direction = -1
                elif teacher_position[0] < 30:
                    teacher_direction = 1
                # Classroom NPC movement
                for npc in classroom_npcs:
                    npc['position'][0] += npc['direction'] * 0.5
                    if npc['position'][0] > ARENA_SIZE - 30:
                        npc['direction'] = -1
                    elif npc['position'][0] < 30:
                        npc['direction'] = 1
                    # NPC collision with marks
                    i = 0
                    while i < len(marks):
                        mx, my, is_tick = marks[i]
                        dist = math.sqrt((npc['position'][0] - mx)**2 + (npc['position'][1] - my)**2)
                        if dist < MARK_SIZE + 20:
                            print(f"NPC at ({npc['position'][0]:.1f}, {npc['position'][1]:.1f}) collected {'tick' if is_tick else 'cross'} mark")
                            marks.pop(i)
                        else:
                            i += 1
                # Projectile movement and collision
                current_time = time.time()
                i = 0
                while i < len(projectiles):
                    proj = projectiles[i]
                    proj[0] += proj[4][0] * PROJECTILE_SPEED
                    proj[1] += proj[4][1] * PROJECTILE_SPEED
                    if current_time - proj[3] > PROJECTILE_LIFETIME or \
                       proj[0] < 0 or proj[0] > ARENA_SIZE or proj[1] < CLASSROOM_Y_MIN or proj[1] > ARENA_SIZE:
                        projectiles.pop(i)
                        print(f"Projectile expired or out of bounds at ({proj[0]:.1f}, {proj[1]:.1f})")
                    else:
                        # Check collision with teacher
                        dist = math.sqrt((proj[0] - teacher_position[0])**2 + (proj[1] - teacher_position[1])**2)
                        if dist < PROJECTILE_SIZE + 40:  # Approximate teacher size
                            exam_score += 1
                            projectiles.pop(i)
                            print(f"Projectile hit teacher, score: {exam_score}")
                        else:
                            i += 1
                # Spawn marks
                if current_time - last_mark_time > random.uniform(1, 2):
                    marks.append([teacher_position[0], TEACHER_Y, random.choice([True, False])])
                    last_mark_time = current_time
                    print(f"Spawned {'tick' if marks[-1][2] else 'cross'} mark at ({teacher_position[0]:.1f}, {TEACHER_Y})")
                # Update marks
                i = 0
                while i < len(marks):
                    marks[i][1] -= MARK_SPEED
                    if marks[i][1] < CLASSROOM_Y_MIN:
                        marks.pop(i)
                        print("Mark hit classroom wall and disappeared")
                    else:
                        mx, my, is_tick = marks[i]
                        dist = math.sqrt((character_position[0] - mx)**2 + (character_position[1] - my)**2)
                        if dist < MARK_SIZE + 20:
                            if is_tick:
                                exam_score += 1
                                print(f"Collected tick mark, score: {exam_score}")
                            else:
                                exam_score -= 1
                                print(f"Hit cross mark, score: {exam_score}")
                            marks.pop(i)
                            if exam_score < 0:
                                terminate_match()
                        else:
                            i += 1

        character_position[0] = new_x
        character_position[1] = new_y
        character_position[2] = oz

        if current_floor == 1:
            for npc in npcs:
                if random.random() < 0.005:
                    npc['rotation'] = random.uniform(0, 360)
                angle_rad = math.radians(npc['rotation'])
                dx = 2 * math.cos(angle_rad)
                dy = 2 * math.sin(angle_rad)
                new_x = npc['position'][0] + dx
                new_y = npc['position'][1] + dy
                new_x = max(HALLWAY_X_MAX + 10, min(new_x, ARENA_SIZE - 30))
                new_y = max(HALLWAY_Y_MIN + 10, min(new_y, HALLWAY_Y_MAX - 30))
                if 1100 <= new_x <= 1700 and ((1150 <= new_y <= 1250) or (1300 <= new_y <= 1400)):
                    npc['rotation'] = (npc['rotation'] + 90) % 360
                else:
                    npc['position'][0] = new_x
                    npc['position'][1] = new_y
        elif current_floor == 6:
            for npc in sixth_floor_npcs:
                if random.random() < 0.01:
                    npc['rotation'] = random.uniform(0, 360)
                angle_rad = math.radians(npc['rotation'])
                dx = 1 * math.cos(angle_rad)
                dy = 1 * math.sin(angle_rad)
                new_x = npc['position'][0] + dx
                new_y = npc['position'][1] + dy
                new_x = max(COUNTER_X_MIN + 10, min(new_x, COUNTER_X_MAX - 10))
                new_y = max(10, min(new_y, COUNTER_Y_BACK - 10))
                npc['position'][0] = new_x
                npc['position'][1] = new_y
    
    glutPostRedisplay()

def display_game():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    configure_camera()
    render_arena()
    render_character()
    if current_floor == 1:
        for npc in npcs:
            render_npc(npc)
    elif current_floor == 6:
        for npc in sixth_floor_npcs:
            render_npc(npc)
        for npc in roaming_npcs_6th:
            render_npc(npc)
        if in_minigame:
            for sphere in minigame_spheres:
                render_sphere(sphere[0], sphere[1], sphere[2])
    elif current_floor == 10:
        if in_exam:
            render_teacher()
            for mark in marks:
                render_mark(mark[0], mark[1], mark[2])
            for proj in projectiles:
                render_projectile(proj[0], proj[1], proj[2])
            for npc in classroom_npcs:
                render_classroom_npc(npc)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    if match_terminated:
        render_label(20, 700, 0, "You FAILED STUDY HARDER" if in_exam else "You died from starvation")
        render_label(20, 680, 0, "Press R to Restart")
    if exam_completed and current_floor == 10 and not in_exam:
        render_label(20, 500, 0, end_message)
        render_label(20, 480, 0, "Press R to continue")
    if show_teleport_label:
        if current_floor == 1:
            label = "Move to 6th Floor"
        elif current_floor == 6:
            label = "Return to 1st Floor" if (SIXTH_FLOOR_TELEPORT_X <= character_position[0] <= SIXTH_FLOOR_TELEPORT_X + TELEPORT_SQUARE_SIZE and
                                             SIXTH_FLOOR_TELEPORT_Y <= character_position[1] <= SIXTH_FLOOR_TELEPORT_Y + TELEPORT_SQUARE_SIZE) else "Move to 10th Floor"
        else:
            label = "Return to 6th Floor"
        render_label(20, 650, 0, f"Press E to {label}")
    if current_floor == 6 and show_eat_label and not in_minigame:
        render_label(20, 620, 0, "Press E to eat")
    if current_floor == 10 and show_exam_label and not in_exam:
        render_label(20, 620, 0, "Press E to start final exam")
    if in_exam:
        render_label(20, 590, 0, "Press F to shoot cheats!")
        render_label(20, 560, 0, "Red are wrong answers, green are correct answers")
        render_label(20, 620, 0, f"Exam Score: {exam_score}/10")
        render_label(20, 590, 0, f"Time: {exam_timer:.1f}")
    if in_minigame:
        color_name = {COLORS[0]: "Red", COLORS[1]: "Green", COLORS[2]: "Blue", COLORS[3]: "Yellow", COLORS[4]: "Magenta"}.get(CHOSEN_COLOR, "None")
        render_label(20, 620, 0, f"Collect {color_name} spheres: {COLLECTED_COUNT}/3")
    render_label(10, 770, 0, f"Character Position: ({character_position[0]:.1f}, {character_position[1]:.1f}, {character_position[2]:.1f})")
    render_label(10, 740, 0, f"Character Rotation: {character_rotation:.1f} degrees")
    render_label(10, 710, 0, f"Current Floor: {current_floor}")
    render_label(10, 680, 0, f"Has ID Card: {has_id_card}")
    if current_floor != 10:
        render_label(10, 650, 0, f"Hunger: {hunger:.1f}")
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glutSwapBuffers()

def initialize_game():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"project")
    reset_match()
    glEnable(GL_DEPTH_TEST)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glutDisplayFunc(display_game)
    glutKeyboardFunc(process_key_press)
    glutKeyboardUpFunc(process_key_release)
    glutSpecialFunc(keyboard_special)
    
    glutIdleFunc(update_game_state)
    glutMainLoop()

if __name__ == "__main__":
    initialize_game()

