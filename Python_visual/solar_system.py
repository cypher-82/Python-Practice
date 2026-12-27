# pip install pygame-ce numpy
import pygame, math, random

W, H, TILT = 1100, 700, 0.55
pygame.init()
screen = pygame.display.set_mode((W, H))
font = pygame.font.SysFont("consolas", 15)
clock = pygame.time.Clock()

# naam, doori (AU), screen radius, size, rang
PLANETS = [("Mercury",0.39,55,4,(190,170,150)), ("Venus",0.72,85,7,(255,190,90)),
           ("Earth",1.00,120,8,(70,150,255)),   ("Mars",1.52,155,6,(255,90,60)),
           ("Jupiter",5.20,235,18,(230,180,130)),("Saturn",9.58,310,15,(240,215,140)),
           ("Uranus",19.2,375,11,(120,230,230)), ("Neptune",30.1,435,11,(80,110,255))]
stars = [(random.randrange(W), random.randrange(H), random.random()) for _ in range(350)]

def glow_circle(pos, radius, color):
    size = radius*8
    s = pygame.Surface((size, size))
    for i in range(12, 0, -1):
        f = (1 - i/13)**2
        pygame.draw.circle(s, [int(c*f*0.45) for c in color], (size//2, size//2), radius + i*radius*0.22)
    screen.blit(s, (pos[0]-size//2, pos[1]-size//2), special_flags=pygame.BLEND_ADD)
    pygame.draw.circle(screen, color, pos, radius)

years, rate, running = 0.0, 0.3, True
while running:
    dt = clock.tick(60)/1000
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_UP: rate *= 1.5
            if e.key == pygame.K_DOWN: rate /= 1.5
    years += rate*dt

    screen.fill((3, 3, 14))
    for sx, sy, p in stars:                              # timtimate stars
        b = int(120 + 120*math.sin(years*8 + p*10)) % 255
        screen.set_at((sx, sy), (b, b, b))

    glow_circle((W//2, H//2), 26, (255, 190, 40))        # Sun
    for name, au, R, size, col in PLANETS:
        pygame.draw.ellipse(screen, (40, 40, 70), (W/2-R, H/2-R*TILT, 2*R, 2*R*TILT), 1)
        T = au**1.5                                      # Kepler: T^2 = a^3
        a = 2*math.pi*years/T                            # angle = 360 degree * (waqt/T)
        x, y = int(W/2 + R*math.cos(a)), int(H/2 + R*math.sin(a)*TILT)
        for k in range(1, 30):                           # chamakti dum (trail)
            ta, f = a - k*0.03, 1 - k/30
            pygame.draw.circle(screen, [int(c*f) for c in col],
                (int(W/2+R*math.cos(ta)), int(H/2+R*math.sin(ta)*TILT)), max(1, int(size*0.4*f)))
        glow_circle((x, y), size, col)
        if name == "Saturn":
            pygame.draw.ellipse(screen, (220, 200, 150), (x-30, y-9, 60, 18), 2)
        screen.blit(font.render(f"{name}  T={T:.2f}y", True, (210, 210, 230)), (x+size, y+size))

    screen.blit(font.render(f"Earth years: {years:.1f}   UP/DOWN = speed", True, (255,255,255)), (15, 15))
    pygame.display.flip()
pygame.quit()