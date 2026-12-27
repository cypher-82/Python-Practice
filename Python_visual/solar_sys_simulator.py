# pip install pygame-ce numpy
import pygame, numpy as np, math

pygame.init()
W, H = 1200, 750
screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
pygame.display.set_caption("Solar Voyager")
clock = pygame.time.Clock()
F = pygame.font.SysFont("consolas", 15); BIG = pygame.font.SysFont("georgia", 30)

# name, distance (AU), period (years), screen radius, size, color, moons, day length, fact
P = [("Sun",0,0,0,22,(255,190,50),"-","25-35 days","Our star: 99.8% of the system's mass."),
 ("Mercury",0.39,0.24,60,4,(190,170,150),"0","59 days","The smallest planet."),
 ("Venus",0.72,0.62,90,7,(255,190,100),"0","243 days","The hottest planet."),
 ("Earth",1.0,1.0,125,8,(80,150,255),"1","24 hours","Our home."),
 ("Mars",1.52,1.88,165,6,(255,100,60),"2","24.6 hours","The red planet."),
 ("Jupiter",5.2,11.86,235,16,(225,180,135),"95+","9.9 hours","The largest planet."),
 ("Saturn",9.58,29.45,305,13,(235,210,140),"140+","10.7 hours","Famous for its rings."),
 ("Uranus",19.2,84.0,370,11,(130,225,230),"27+","17 hours","Spins on its side."),
 ("Neptune",30.1,164.8,430,11,(80,110,255),"14+","16 hours","Has the fastest winds.")]
phase = [i*2.1 for i in range(9)]     # current angle of each planet
mult = [1.0]*9                        # individual speed multiplier

# The orbital plane is tilted about 60 degrees to the galactic plane
U = np.array([1.0, 0, 0]); V = np.array([0, 0.5, 0.866])
GO = np.array([0, 1.0, 0])            # direction of the Sun's travel
DRIFT = 110                           # travel speed (not to scale).

rng = np.random.default_rng(1)
stars = rng.uniform(-900, 900, (1600, 3))
shine = rng.uniform(0.25, 1, 1600)**2
n = 9000
gr = rng.exponential(150, n) + 8
ga = rng.integers(0, 4, n)*math.pi/2 + gr*0.012 + rng.normal(0, 0.22, n)
gal = np.c_[gr*np.cos(ga), gr*np.sin(ga), rng.normal(0, 7, n)]
mix = np.clip(gr/300, 0, 1)[:, None]
gal_col = ((1-mix)*[255, 215, 160] + mix*[100, 140, 255])*rng.uniform(0.35, 1, (n, 1))
ring_r = rng.uniform(1.45, 2.3, 1400); ring_a = rng.uniform(0, 2*math.pi, 1400)
ring_r = ring_r[(ring_r < 1.9) | (ring_r > 2.0)]; ring_a = ring_a[:len(ring_r)]   # ring gap

def noise(p, freq, seed):             # smooth 3D noise made from random waves
    g = np.random.default_rng(seed); total = 0
    for o in range(4):
        for _ in range(3):
            d = g.normal(size=3); d *= freq*2**o/np.linalg.norm(d)
            total = total + np.sin(p @ d + g.uniform(0, 6.3))/2**o
    return total/3

def texture(i, p):                    # surface color for points p on a unit sphere
    base = np.array(P[i][5], float)
    a = noise(p, 3, i)[..., None]
    lat = p[..., 1]
    if i in (5, 6, 7, 8):             # gas giants: cloud bands
        band = np.sin(lat*(18 if i < 7 else 7) + a[..., 0]*1.5)[..., None]
        col = base*(0.85 + (0.22 if i < 7 else 0.07)*band)
        if i == 5:                    # Jupiter's red spot
            spot = np.sum((p - [0.3, -0.35, 0.89])**2, -1) < 0.04
            col[spot] = [190, 90, 60]
    elif i == 3:                      # Earth: ocean, land, ice and clouds
        col = np.where(a > 0.12, [70, 135, 60], [25, 70, 170]).astype(float)
        col[np.abs(lat) > 0.86] = [235, 240, 250]
        cloud = np.clip(noise(p, 5, 40)*1.6 - 0.2, 0, 1)[..., None]
        col = col*(1-cloud) + 245*cloud
    else:                             # rocky planets and the Sun
        col = base*(0.85 + (0.35 if i else 0.3)*noise(p, 6 if i else 14, i+9)[..., None])
    return col

cache = {}
def sphere(i, r, light, spin):        # lit 3D-looking ball as an image
    key = (i, r, tuple(np.round(light, 1)), int(spin*12) % 75)
    if key in cache: return cache[key]
    if len(cache) > 400: cache.clear()
    g = (np.arange(2*r) - r + 0.5)/r
    x, y = np.meshgrid(g, -g, indexing="ij")
    rr = x*x + y*y
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    c, s_ = math.cos(key[3]/12), math.sin(key[3]/12)
    p = np.stack([x*c + z*s_, y, z*c - x*s_], -1)     # spin the planet
    col = texture(i, p)
    if i:                             # day and night side
        lit = np.clip(x*light[0] + y*light[1] + z*light[2], 0, 1)
        col = col*(0.38 + 0.9*lit**0.8)[..., None]
    else:                             # Sun: darker edge
        col = col*(0.6 + 0.6*z)[..., None]
    img = pygame.Surface((2*r, 2*r), pygame.SRCALPHA)
    pygame.surfarray.pixels3d(img)[:] = np.clip(col, 0, 255).astype(np.uint8)
    pygame.surfarray.pixels_alpha(img)[:] = (np.clip((1 - np.sqrt(rr))*r, 0, 1)*255).astype(np.uint8)
    cache[key] = img
    return img

t, rate, sel = 0.0, 0.25, 3
paused, galaxy, drag, moved = False, False, False, 0
yaw, pitch, zoom = 0.6, 0.35, 1.2

def view(pts):                        # 3D points -> camera space (right, up, depth)
    x, y, z = np.atleast_2d(pts).T
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    x, y = x*cy - y*sy, x*sy + y*cy
    return np.c_[x, z*cp - y*sp, y*cp + z*sp]

def screen_xy(v):
    return np.c_[W/2 + v[:, 0]*zoom, H/2 - v[:, 1]*zoom]

def project(pts):
    return screen_xy(view(pts))

def dots(pts, cols):                  # draw thousands of points quickly
    q = pts.astype(int)
    ok = (q[:, 0] >= 0) & (q[:, 0] < W-1) & (q[:, 1] >= 0) & (q[:, 1] < H-1)
    px = pygame.surfarray.pixels3d(screen)
    px[q[ok, 0], q[ok, 1]] = cols[ok].astype(np.uint8)
    del px

def pos(i):
    return (U*math.cos(phase[i]) + V*math.sin(phase[i]))*P[i][3]

def glow(p, r, col, strength=0.4):
    r = max(2, int(r)); s = pygame.Surface((r*8, r*8))
    for k in range(16, 0, -1):
        f = (1 - k/17)**2*strength
        pygame.draw.circle(s, [int(c*f) for c in col], (r*4, r*4), r + k*r*0.17)
    screen.blit(s, (p[0]-r*4, p[1]-r*4), special_flags=pygame.BLEND_ADD)

def nebula(size):                     # soft colored clouds in the background
    g = np.random.default_rng(7)
    a = g.random((14, 9, 1))**3; b = g.random((14, 9, 1))**3
    img = a*[18, 6, 28] + b*[2, 12, 24] + [2, 3, 9]
    return pygame.transform.smoothscale(pygame.surfarray.make_surface(img.astype(np.uint8)), size)

def text(s, x, y, col=(210,215,235), font=F):
    screen.blit(font.render(s, True, col), (x, y))

LABELS = ["Speed -", "Speed +", "Pause", "Galaxy", "Reset"]
def action(name):
    global rate, paused, galaxy, yaw, pitch, zoom
    if name == "Speed -": rate /= 1.5
    if name == "Speed +": rate *= 1.5
    if name == "Pause": paused = not paused
    if name == "Galaxy": galaxy = not galaxy; zoom = 1.2
    if name == "Reset":
        yaw, pitch, zoom, rate = 0.6, 0.35, 1.2, 0.25
        mult[:] = [1.0]*9

running, hits, bg = True, [], None
while running:
    dt = clock.tick(60)/1000
    W, H = screen.get_size()
    buttons = [(pygame.Rect(20 + i*100, H-50, 92, 32), s) for i, s in enumerate(LABELS)]
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        elif e.type == pygame.MOUSEWHEEL: zoom = min(6, max(0.25, zoom*1.12**e.y))
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1: drag, moved = True, 0
        elif e.type == pygame.MOUSEMOTION and drag:
            moved += abs(e.rel[0]) + abs(e.rel[1])
            yaw += e.rel[0]*0.006
            pitch = max(-1.5, min(1.5, pitch + e.rel[1]*0.006))
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
            drag = False
            if moved < 6:
                b = [s for r, s in buttons if r.collidepoint(e.pos)]
                if b: action(b[0])
                else:
                    for i, p, r in hits:
                        if math.dist(p, e.pos) < r + 8: sel = i; break
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_SPACE: action("Pause")
            if e.key == pygame.K_UP: action("Speed +")
            if e.key == pygame.K_DOWN: action("Speed -")
            if e.key == pygame.K_RIGHT: mult[sel] *= 1.25     # selected planet only
            if e.key == pygame.K_LEFT: mult[sel] /= 1.25
    if not paused:                 # advance time
        t += rate*dt
        for i in range(1, 9):
            phase[i] += 2*math.pi*rate*dt/P[i][2]*mult[i]

    hits = []
    if bg is None or bg.get_size() != (W, H): bg = nebula((W, H))
    screen.blit(bg, (0, 0))
    travel = GO*DRIFT*t if not galaxy else 0      # stars stream past as the Sun travels
    dots(project((stars - travel + 900) % 1800 - 900), shine[:, None]*np.array([220, 228, 255]))

    if galaxy:
        dots(project(gal), gal_col)
        glow(project([0,0,0])[0], 22*zoom, (255,215,150), 0.7)
        a = t*0.15
        q = project([260*math.cos(a), 260*math.sin(a), 0])[0]
        glow(q, 7*zoom, (255,190,50), 0.9); pygame.draw.circle(screen, (255,230,150), q, 4)
        text("You are here (Sun)", q[0]+14, q[1]-8)
        text("One galactic orbit takes about 230 million years", 20, 20, (255,210,120))
    else:
        cam = view([pos(i) for i in range(9)])
        xy = screen_xy(cam)
        for i in np.argsort(-cam[:, 2]):          # far objects first
            i = int(i); q = xy[i]
            r = max(3, min(110, int(P[i][4]*1.5*zoom**0.8)))
            d = cam[0] - cam[i]
            light = np.array([d[0], d[1], -d[2]])/(np.linalg.norm(d) or 1)
            rings = []
            if i == 6:                            # Saturn's particle rings
                a = ring_a + t
                ring = np.c_[np.cos(a), np.sin(a), a*0]*(ring_r*r/zoom)[:, None]
                rv = view(ring)
                for side in (rv[:, 2] > 0, rv[:, 2] <= 0):
                    pts = q + rv[side, :2]*[zoom, -zoom]
                    rings.append((pts, np.tile([200, 180, 140], (len(pts), 1))))
                dots(*rings[0])                   # back half
            if i == 0: glow(q, r*1.15, (255,140,30), 0.85)
            elif i in (3, 7, 8): glow(q, r*0.8, P[i][5], 0.3)   # thin atmosphere
            screen.blit(sphere(i, r, light, t*(1.5 if i else 0.4)), (q[0]-r, q[1]-r))
            if rings: dots(*rings[1])             # front half
            if i == 3:                            # our Moon
                m = pos(3) + np.array([math.cos(t*8), math.sin(t*8), 0])*(r*2.4/zoom)
                pygame.draw.circle(screen, (190,190,195), project(m)[0], max(2, r//4))
            hits.append((i, q, r))
            text(P[i][0], q[0]+r+5, q[1]+r*0.4)
        hits.reverse()                            # nearest object wins the click

        name, au, yr, _, _, col, moons, day, note = P[sel]
        panel = pygame.Surface((300, 225), pygame.SRCALPHA); panel.fill((12,18,38,210))
        screen.blit(panel, (W-320, 20))
        text(name, W-302, 32, col, BIG)
        rows = [f"Distance from Sun : {au} AU", f"One year : {yr} Earth years",
                f"Rotation : {day}", f"Moons    : {moons}", note,
                f"Speed x{mult[sel]:.2f}  (LEFT/RIGHT)"]
        for k, row in enumerate(rows): text(row, W-302, 80 + k*24)

    for r, label in buttons:
        pygame.draw.rect(screen, (30,40,75), r, border_radius=8)
        text(label, r.x+14, r.y+9)
    text(f"Sim speed: {rate:.2f} years/sec | Time: {t:.1f} years", 20, H-80)
    pygame.display.flip()
pygame.quit()