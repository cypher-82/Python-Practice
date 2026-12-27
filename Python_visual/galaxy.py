# pip install pygame-ce numpy
import pygame, numpy as np

W, H, N, ARMS = 1000, 700, 14000, 4
pygame.init()
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
rng = np.random.default_rng()

# Har star: center se doori (r) aur angle
r = rng.exponential(90, N) + 5
arm = rng.integers(0, ARMS, N) * (2*np.pi/ARMS)
angle = arm + r*0.022 + rng.normal(0, 0.28, N)     # spiral: angle doori ke sath barhta hai
speed = 1.2 / np.sqrt(r + 20)                      # andar wale stars tez

t = np.clip(r/300, 0, 1)[:, None]                  # 0=center, 1=kinara
color = (1-t)*np.array([255, 200, 120]) + t*np.array([80, 120, 255])
color[rng.random(N) < 0.06] = [255, 80, 200]       # pink nebula dots
color *= rng.uniform(0.3, 1.0, N)[:, None]

def glow(surf):
    for k in (4, 10):                              # chhota karo, bara karo = blur
        small = pygame.transform.smoothscale(surf, (W//k, H//k))
        surf.blit(pygame.transform.smoothscale(small, (W, H)), (0, 0),
                  special_flags=pygame.BLEND_ADD)

zoom, running = 1.3, True
while running:
    dt = clock.tick(60)/1000
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        if e.type == pygame.MOUSEWHEEL: zoom = min(4, max(0.4, zoom*(1.1**e.y)))

    angle += speed*dt
    tilt = 0.25 + 0.75*pygame.mouse.get_pos()[1]/H  # mouse upar/neeche = tilt
    x = (W/2 + r*np.cos(angle)*zoom).astype(int)
    y = (H/2 + r*np.sin(angle)*zoom*tilt).astype(int)
    ok = (x >= 0) & (x < W-1) & (y >= 0) & (y < H-1)

    img = np.zeros((W, H, 3))
    np.add.at(img, (x[ok], y[ok]), color[ok])
    frame = pygame.surfarray.make_surface(np.minimum(img, 255).astype(np.uint8))
    glow(frame)
    screen.blit(frame, (0, 0))
    pygame.display.flip()
pygame.quit()