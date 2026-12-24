import pygame as pg
import math
import random
import sys
sys.setrecursionlimit(20000)
pg.init()

Width = 1920
Height = 1080

center = (Width//2, Height//2)
fps = 60
screen = pg.display.set_mode((Width,Height))
clock = pg.time.Clock()

cell_width = 30

tiles = {'grass':(100,150,0), 'water':(10,150,100), 'sand':(200,200,10), 'forest':(0,100,20), 'desert':(150,100,0)}
valid_pairs = {'grass':['grass','sand','forest','water'], 'water': ['sand','water','grass'], 'sand':['sand','water','grass','desert'], 'forest':['forest','grass'], 'desert':['sand','desert']}

weighted_valid_pairs = {'grass': {'grass': .7, 'sand': .1, 'forest': .15, 'water':.05},
                        'water': {'sand': .1, 'water': .8, 'grass':.1},
                        'sand': {'sand': .7, 'water': .1, 'grass': .1, 'desert': .1},    
                        'forest': {'forest': .5, 'grass': .5},    
                        'desert': {'sand': .6, 'desert': .2, 'water':.2}}
def build_grid():
    tile_map = {}
    for x in range(0,Width, cell_width):
        for y in range(0,Height, cell_width):
            tile_map[(x,y)] = ['grass','water','water','sand','forest','desert']

    return tile_map

def find_next(tile_map):
    next_tile = min((pos for pos in tile_map.keys() if len(tile_map[pos]) > 1),key=lambda pos: len(tile_map[pos]),default=None)
    return next_tile

def get_neighbors(tile):
    x,y = tile
    neighbors = []
    for dx in [-cell_width, cell_width]:
        if 0 <= x+dx < Width:
            neighbors.append((x+dx, y))

    for dy in [-cell_width, cell_width]:
        if 0 <= y+dy < Height:
            neighbors.append((x, y+dy))
    return neighbors

def get_options(tile, valid_pairs):
    options = set()
    for choice in tile:
        for type in valid_pairs[choice]:
            options.add(type)
    return options


def draw(tile_map, tile):
    if len(tile_map[tile]) ==1:
        pg.draw.rect(screen, tiles[tile_map[tile][0]], (tile[0],tile[1], cell_width, cell_width))

def propogate_tile(tile, tile_map):
    neighbors = get_neighbors(tile)
    options = get_options(tile_map[tile], valid_pairs)
    for neighbor in neighbors:
        
        new_list = list(set(tile_map[neighbor]).intersection(options))

        if len(tile_map[neighbor]) > len(new_list):
            tile_map[neighbor] = new_list
            draw(tile_map, neighbor)
            propogate_tile(neighbor, tile_map)
    
def choose(tile, tile_map, weighted_options):
    options = tile_map[tile]
    neighbors = get_neighbors(tile)
    sum_probabilites = [sum(weighted_options[tile_map[neighbor][0]][opt] for neighbor in neighbors if len(tile_map[neighbor]) == 1) for opt in options]
    
    if sum(sum_probabilites) == 0:
        return [random.choice(options)]

    return random.choices(options, weights=sum_probabilites)
    

def main():
    tile_map = build_grid()

    generating = True
    running = True
    screen.fill('black')
    while running:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False
                if event.key == pg.K_r:
                    tile_map = build_grid()
                    screen.fill('black')
                    generating = True

        if generating:
            next_tile = find_next(tile_map)

            if next_tile is None:
                generating = False
            else:
                selection = choose(next_tile, tile_map, weighted_valid_pairs)
                tile_map[next_tile] = selection
                draw(tile_map, next_tile)
                propogate_tile(next_tile, tile_map)
                
        
        pg.display.flip()

    pg.quit()

main()