import pygame as pg
import math
import random
import numpy as np

Width = 800
Height = 800
cell_width = 80
center = (Width//2, Height//2)
fps = 60
screen = pg.display.set_mode((Width,Height))
clock = pg.time.Clock()

tiles = {
    'snow':        (245, 247, 250),
    'mountain':    (181, 177, 170),
    'rock':        (138, 130, 120),
    'deep_rock':   (110, 101,  86),
    'light_grass': (165, 198, 107),
    'grass':       (100, 159,  70),
    'dark_grass':  ( 60, 115,  55),
    'sand':        (227, 209, 154),
    'water':       ( 82, 157, 197),
    'mid_water':   ( 50, 111, 158),
    'deep_water':  ( 27,  66, 107)
}

ranges = {
    .30: 'deep_water',
    .35: 'mid_water',
    .40: 'water',
    .45: 'sand',
    .5: 'light_grass',
    .55: 'grass',
    .6: 'dark_grass',
    .65: 'rock',
    .7:'deep_rock',
    .75: 'mountain',
    1.0: 'snow'
}

def lerp(a,b,t):
    return a + (b-a) * t

def smooth(t):
    #return 6*(t**5) - 15*(t**4) + 10*(t**3)
    return 3*(t**2) - 2*(t**3)
    #return (1 - math.cos(math.pi*t))/2
    #return t**2 / (t**2 + (1-t)**2)
    return t

def create_grid():
    grid = []
    for x in range(0,Width+1, cell_width):
        for y in range(0, Height+1, cell_width):
            grid.append((x,y))
    return grid

def init_corners(grid):
    corners = {}
    for point in grid:
        angle = math.radians(random.randint(0, 359))
        corners[point] = pg.Vector2((math.cos(angle),math.sin(angle)))
    return corners

def lerp_it(corners, screen_gradient):
    for x in range(Width):
        left = (x // cell_width) * cell_width
        right = left + cell_width
        x_ratio = smooth((x - left) / cell_width)
    
        for y in range(Height):
            point = pg.Vector2((x,y))
            dots = []

            top = (y // cell_width) * cell_width
            bottom = top + cell_width
            y_ratio = smooth((y-top)/cell_width)

            for corner in [(left,top),(left,bottom),(right,top),(right,bottom)]:
                displacement = point - pg.Vector2(corner)
                displacement.x /= cell_width
                displacement.y /= cell_width
                dots.append(displacement.dot(corners[corner]))

            top = lerp(dots[0], dots[2], (x_ratio))
            bottom = lerp(dots[1], dots[3], (x_ratio))
            screen_gradient[(x,y)] = lerp(top, bottom, (y_ratio))
            

def draw(grid, minimum):
    pixels = pg.surfarray.pixels3d(screen)
    value = (grid+1)/2 + minimum
    lower = -np.inf
    for upper_bound, tile in ranges.items():
        mask = (value > lower) & (value <= upper_bound)
        pixels[mask] = tiles[tile]
        lower = upper_bound

    pixels[value > 1.0] = tiles['snow']

    del pixels
    pg.display.flip()

def main():
    
    level = 0
    corners = init_corners(create_grid())
    screen_gradient = np.zeros((Width, Height))
    lerp_it(corners,screen_gradient)
    
    running = True
    while running:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False

                if event.key == pg.K_UP:
                    level += 0.01
                    draw(screen_gradient, level)
                if event.key == pg.K_DOWN:
                    level -= 0.01
                    draw(screen_gradient, level)
        pg.display.flip()
    pg.quit()

main()