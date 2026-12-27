# pip install pygame-ce numpy
import pygame, numpy as np

W, H = 800, 800
pygame.init()
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
rng = np.random.default_rng()

# 3D rose ka formula (x = pankhri ki lambai, th = ghoomne ka angle)
x, th = np.meshgrid(np.linspace(0, 1, 420), np.linspace(-2*np.pi, 15*np.pi, 1800))
phi = (np.pi/2)*np.exp(-th/(8*np.pi))
edge = 1 - 0.5*(1.25*(1 - np.mod(3.6*th, 2*np.pi)/np.pi)**2 - 0.25)**2   # pankhri ka kinara
yy = 1.95653*x**2*(1.27689*x - 1)**2*np.sin(phi)
rad = edge*(x*np.sin(phi) + yy*np.cos(phi))
X = (rad*np.sin(th)).ravel()
Y = (rad*np.cos(th)).ravel()
Z = (edge*(x*np.cos(phi) - yy*np.sin(phi))).ravel()
tip = (x**2).ravel()[:, None]                                # 0=andar, 1=kinara
shade = (0.45 + 0.55*edge**4).ravel()[:, None]

THEMES = [((110,0,40), (255,70,130)), ((60,0,120), (90,200,255)), ((150,40,0), (255,215,70))]
dust = rng.random((160, 3))                                  # urte hue sparkles
theme, t, running = 0, 0.0, True

def glow(surf):
    for k in (6, 14):
        small = pygame.transform.smoothscale(surf, (W//k, H//k))
        big = pygame.transform.smoothscale(small, (W, H))
        big.set_alpha(30)
        surf.blit(big, (0, 0), special_flags=pygame.BLEND_ADD)

while running:
    t += clock.tick(30)/1000
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        if e.type == pygame.MOUSEBUTTONDOWN:                 # click = naya rang
            theme = (theme + 1) % len(THEMES)

    bloom = min(1.0, 0.15 + t/5)                             # khilne ka animation
    spin, tilt = t*0.5, 0.95
    rx = (X*np.cos(spin) - Y*np.sin(spin))*bloom
    ry = (X*np.sin(spin) + Y*np.cos(spin))*bloom
    up = Z*np.cos(tilt) - ry*np.sin(tilt)
    depth = ry*np.cos(tilt) + Z*np.sin(tilt)

    px = np.clip((W/2 + rx*260).astype(int), 0, W-2)
    py = np.clip((H*0.40 - up*260).astype(int), 0, H-2)
    a, b = np.array(THEMES[theme])
    col = np.clip((a + tip*(b - a))*shade, 0, 255).astype(np.uint8)

    img = np.zeros((W, H, 3), np.uint8)
    order = np.argsort(depth)                                # door pehle, qareeb baad mein
    for dx in (0, 1):
        for dy in (0, 1):
            img[px[order]+dx, py[order]+dy] = col[order]

    frame = pygame.Surface((W, H))
    pygame.draw.arc(frame, (40,190,90), (W//2, int(H*0.63), 160, 420), 1.6, 3.14, 7)     # tana
    pygame.draw.ellipse(frame, (30,150,70), (W//2-80, int(H*0.87), 95, 38))             # patta
    flower = pygame.surfarray.make_surface(img)
    flower.set_colorkey((0, 0, 0))                           # kala hissa transparent
    frame.blit(flower, (0, 0))                               # phool tane ke UPAR
    for sx, sy, s in dust:
        pos = (int(sx*W), int((sy - t*0.03*(0.5+s)) % 1 * H))
        c = int(127 + 127*np.sin(t*3 + s*20))
        pygame.draw.circle(frame, (c, c, int(c*0.7)), pos, 1 + int(s*2))
    glow(frame)
    screen.blit(frame, (0, 0))
    pygame.display.flip()
pygame.quit()