import pygame
import math
from config import *

class FogSystem:
    def __init__(self, game):
        self.game = game
        
        # 迷雾数据 - 记录哪些区域已探索
        self.fog_width = int(MAP_WIDTH // FOG_TILE_SIZE)
        self.fog_height = int(MAP_HEIGHT // FOG_TILE_SIZE)
        
        # 探索数据 - True表示已探索
        self.explored = [[False for _ in range(self.fog_height)] for _ in range(self.fog_width)]
        
        # 视野范围
        self.day_vision = DAY_VISION_RANGE
        self.night_vision = NIGHT_VISION_RANGE
        
        # 迷雾表面（用于渲染）
        self.fog_surface = None
    
    def update(self):
        """更新迷雾 - 探索玩家周围区域"""
        if not self.game.player:
            return
        
        # 计算当前视野范围
        time_percent = self.game.day_time / DAY_LENGTH
        is_night = time_percent > NIGHT_START
        
        if is_night:
            vision_range = self.night_vision
        else:
            vision_range = self.day_vision
        
        # 天气影响视野
        if self.game.current_weather == 'foggy':
            vision_range *= 0.5
        elif self.game.current_weather in ['light_rain', 'heavy_rain']:
            vision_range *= 0.7
        
        # 玩家位置（迷雾格子坐标）
        player_fog_x = int(self.game.player.x // FOG_TILE_SIZE)
        player_fog_y = int(self.game.player.y // FOG_TILE_SIZE)
        
        # 探索周围区域
        radius = int(vision_range // FOG_TILE_SIZE) + 1
        
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                # 圆形视野
                if dx*dx + dy*dy <= radius*radius:
                    fx = player_fog_x + dx
                    fy = player_fog_y + dy
                    
                    if 0 <= fx < self.fog_width and 0 <= fy < self.fog_height:
                        self.explored[fx][fy] = True
    
    def is_explored(self, x, y):
        """检查指定位置是否已探索"""
        fx = int(x // FOG_TILE_SIZE)
        fy = int(y // FOG_TILE_SIZE)
        
        if 0 <= fx < self.fog_width and 0 <= fy < self.fog_height:
            return self.explored[fx][fy]
        return False
    
    def render(self, screen, camera):
        """渲染迷雾"""
        # 计算可见区域
        start_fog_x = max(0, int(camera.x // FOG_TILE_SIZE) - 1)
        start_fog_y = max(0, int(camera.y // FOG_TILE_SIZE) - 1)
        
        end_fog_x = min(self.fog_width, int((camera.x + SCREEN_WIDTH) // FOG_TILE_SIZE) + 2)
        end_fog_y = min(self.fog_height, int((camera.y + SCREEN_HEIGHT) // FOG_TILE_SIZE) + 2)
        
        # 绘制未探索区域
        for fx in range(start_fog_x, end_fog_x):
            for fy in range(start_fog_y, end_fog_y):
                if not self.explored[fx][fy]:
                    screen_x = int(fx * FOG_TILE_SIZE - camera.x)
                    screen_y = int(fy * FOG_TILE_SIZE - camera.y)
                    
                    pygame.draw.rect(screen, (0, 0, 0),
                                    (screen_x, screen_y, FOG_TILE_SIZE, FOG_TILE_SIZE))
