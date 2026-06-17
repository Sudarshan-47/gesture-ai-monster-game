import pygame
import random

pygame.init()
font = pygame.font.SysFont(None,40)

def run_game(direction):

    global snake_pos, food, score

    if direction=="LEFT":
        snake_pos[0]-=10
    if direction=="RIGHT":
        snake_pos[0]+=10
    if direction=="UP":
        snake_pos[1]-=10
    if direction=="DOWN":
        snake_pos[1]+=10

    if snake_pos==food:
        score+=1
        food=[random.randrange(50)*10, random.randrange(40)*10]

    return snake_pos, food, score
