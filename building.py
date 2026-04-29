import pygame
import math
from config import *

class Building:
    def __init__(self, x, y, building_type, game):
        self.x = x
        self.y = y
        self.building_type = building_type
        self.game = game
        
        # 获取建筑属性
        building_data = BUILDING_TYPES.get(building_type, {})
        self.max_health = building_data.get('health', 100)
        self.health = self.max_health
        
        # 建筑尺寸
        if building_type in ['foundation', 'wooden_wall', 'iron_gate', 'fence', 'roof']:
            self.width = TILE_SIZE
            self.height = TILE_SIZE
        elif building_type == 'storage_box':
            self.width = 48
            self.height = 48
        elif building_type == 'workbench':
            self.width = 64
            self.height = 48
        elif building_type == 'farmland':
            self.width = TILE_SIZE
            self.height = TILE_SIZE
        elif building_type == 'campfire':
            self.width = 40
            self.height = 40
        elif building_type == 'trap':
            self.width = 32
            self.height = 32
        else:
            self.width = TILE_SIZE
            self.height = TILE_SIZE
        
        # 建筑特定属性
        self.is_solid = building_type not in ['foundation', 'campfire', 'trap', 'farmland']
        
        # 储物箱
        self.inventory = [None] * 18 if building_type == 'storage_box' else None
        
        # 农田属性
        if building_type == 'farmland':
            self.crop = None
            self.growth_stage = 0
            self.growth_progress = 0
            self.watered = False
            self.fertilized = False
        
        # 篝火属性
        if building_type == 'campfire':
            self.is_lit = False
            self.fuel = 0
            self.particles = []
        
        # 陷阱属性
        if building_type == 'trap':
            self.triggered = False
            self.damage = 30
    
    def update(self):
        """更新建筑"""
        # 篝火更新
        if self.building_type == 'campfire' and self.is_lit:
            self.fuel -= 0.01
            if self.fuel <= 0:
                self.is_lit = False
            
            # 添加粒子效果
            if self.game.game_time % 10 == 0:
                import random
                self.particles.append({
                    'x': self.x + random.randint(-10, 10),
                    'y': self.y - 5,
                    'life': 60,
                    'speed_y': -1 - random.random()
                })
            
            # 更新粒子
            for particle in self.particles[:]:
                particle['y'] += particle['speed_y']
                particle['life'] -= 1
                if particle['life'] <= 0:
                    self.particles.remove(particle)
        
        # 农田更新
        if self.building_type == 'farmland' and self.crop:
            # 生长逻辑
            if self.watered:
                self.growth_progress += 0.02
                
                # 天气影响
                if self.game.current_weather in ['light_rain', 'heavy_rain']:
                    self.watered = True  # 下雨自动浇水
                    self.growth_progress += 0.01
            else:
                self.growth_progress += 0.005
            
            # 进入下一生长阶段
            if self.growth_progress >= 100:
                self.growth_progress = 0
                if self.growth_stage < 3:
                    self.growth_stage += 1
            
            # 消耗水分
            if self.game.game_time % 600 == 0:  # 每10秒
                self.watered = False
        
        # 陷阱触发检测
        if self.building_type == 'trap' and not self.triggered:
            # 检查玩家
            if self.game.player:
                dist = math.sqrt((self.x - self.game.player.x)**2 + (self.y - self.game.player.y)**2)
                if dist < 20:
                    # 玩家踩到陷阱，触发
                    self.triggered = True
                    self.game.player.take_damage(self.damage)
            
            # 检查怪物
            for monster in self.game.monsters:
                dist = math.sqrt((self.x - monster.x)**2 + (self.y - monster.y)**2)
                if dist < 20:
                    self.triggered = True
                    monster.take_damage(self.damage)
    
    def add_fuel(self, fuel_amount):
        """给篝火添加燃料"""
        if self.building_type == 'campfire':
            self.fuel = min(100, self.fuel + fuel_amount)
            if self.fuel > 0:
                self.is_lit = True
            return True
        return False
    
    def plant_crop(self, seed_type):
        """种植作物"""
        if self.building_type == 'farmland' and not self.crop:
            self.crop = seed_type
            self.growth_stage = 0
            self.growth_progress = 0
            return True
        return False
    
    def harvest(self):
        """收获作物"""
        if self.building_type == 'farmland' and self.crop and self.growth_stage >= 3:
            # 收获
            crop_name = self.crop
            if crop_name == 'seed':
                crop_name = 'berry'  # 默认收获浆果
            
            self.crop = None
            self.growth_stage = 0
            self.growth_progress = 0
            
            import random
            return [(crop_name, random.randint(2, 4))]
        return []
    
    def water(self):
        """浇水"""
        if self.building_type == 'farmland':
            self.watered = True
            return True
        return False
    
    def take_damage(self, damage):
        """受到伤害"""
        self.health -= damage
        if self.health <= 0:
            return True  # 被摧毁
        return False
    
    def render(self, screen, camera):
        """渲染建筑"""
        screen_x = int(self.x - camera.x)
        screen_y = int(self.y - camera.y)
        
        # 建筑颜色
        building_colors = {
            'foundation': (180, 160, 140),
            'wooden_wall': BROWN,
            'iron_gate': (100, 100, 120),
            'fence': (139, 90, 43),
            'roof': (160, 80, 40),
            'storage_box': (200, 180, 140),
            'workbench': (180, 140, 100),
            'farmland': (139, 115, 85),
            'campfire': (100, 80, 60),
            'trap': (80, 80, 80)
        }
        
        color = building_colors.get(self.building_type, GRAY)
        
        # 绘制建筑
        if self.building_type == 'wooden_wall':
            pygame.draw.rect(screen, color,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height))
            # 木纹
            pygame.draw.rect(screen, DARK_BROWN,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height), 2)
        
        elif self.building_type == 'iron_gate':
            pygame.draw.rect(screen, color,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height))
            # 金属纹理
            pygame.draw.rect(screen, DARK_GRAY,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height), 3)
            # 门
            pygame.draw.rect(screen, (150, 150, 150),
                            (screen_x - 10, screen_y - self.height // 4, 20, self.height // 2))
        
        elif self.building_type == 'storage_box':
            pygame.draw.rect(screen, color,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height))
            # 盖子
            pygame.draw.rect(screen, (180, 160, 120),
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, 10))
            # 锁
            pygame.draw.rect(screen, (100, 80, 60),
                            (screen_x - 5, screen_y - 5, 10, 10))
        
        elif self.building_type == 'workbench':
            pygame.draw.rect(screen, color,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height))
            # 工具
            pygame.draw.line(screen, (150, 150, 150),
                            (screen_x - 15, screen_y - 10), (screen_x - 5, screen_y + 10), 3)
            pygame.draw.line(screen, (150, 150, 150),
                            (screen_x + 5, screen_y - 10), (screen_x + 15, screen_y + 10), 3)
        
        elif self.building_type == 'farmland':
            # 耕地
            pygame.draw.rect(screen, color,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height))
            # 垄
            for i in range(3):
                pygame.draw.line(screen, (120, 90, 60),
                                (screen_x - self.width // 2, screen_y - 10 + i * 10),
                                (screen_x + self.width // 2, screen_y - 10 + i * 10), 2)
            
            # 浇水效果
            if self.watered:
                pygame.draw.rect(screen, (100, 140, 100),
                                (screen_x - self.width // 2, screen_y - self.height // 2,
                                 self.width, self.height), 3)
            
            # 作物
            if self.crop:
                crop_colors = [(100, 200, 100), (0, 180, 0), (0, 150, 0), (0, 120, 0)]
                crop_color = crop_colors[min(self.growth_stage, 3)]
                
                if self.growth_stage == 0:
                    # 种子
                    pygame.draw.circle(screen, (180, 160, 100), (screen_x, screen_y), 3)
                elif self.growth_stage == 1:
                    # 幼苗
                    pygame.draw.line(screen, crop_color, (screen_x, screen_y), (screen_x, screen_y - 10), 2)
                    pygame.draw.circle(screen, crop_color, (screen_x, screen_y - 12), 4)
                elif self.growth_stage == 2:
                    # 生长中
                    pygame.draw.line(screen, crop_color, (screen_x, screen_y), (screen_x, screen_y - 15), 2)
                    pygame.draw.circle(screen, crop_color, (screen_x - 8, screen_y - 10), 5)
                    pygame.draw.circle(screen, crop_color, (screen_x + 8, screen_y - 10), 5)
                    pygame.draw.circle(screen, crop_color, (screen_x, screen_y - 18), 6)
                else:
                    # 成熟
                    pygame.draw.line(screen, crop_color, (screen_x, screen_y), (screen_x, screen_y - 20), 3)
                    pygame.draw.circle(screen, RED, (screen_x - 10, screen_y - 15), 6)
                    pygame.draw.circle(screen, RED, (screen_x + 10, screen_y - 15), 6)
                    pygame.draw.circle(screen, RED, (screen_x, screen_y - 25), 8)
        
        elif self.building_type == 'campfire':
            # 石头圈
            pygame.draw.circle(screen, color, (screen_x, screen_y), 15)
            
            if self.is_lit:
                # 火焰
                pygame.draw.circle(screen, ORANGE, (screen_x, screen_y - 5), 10)
                pygame.draw.circle(screen, YELLOW, (screen_x, screen_y - 8), 6)
                pygame.draw.circle(screen, (255, 200, 100), (screen_x, screen_y - 10), 3)
                
                # 粒子
                for particle in self.particles:
                    px = int(particle['x'] - camera.x)
                    py = int(particle['y'] - camera.y)
                    alpha = particle['life'] / 60
                    pygame.draw.circle(screen, (255, int(150 * alpha), 0), (px, py), 2)
            else:
                # 未点燃的木头
                pygame.draw.line(screen, BROWN, (screen_x - 10, screen_y), (screen_x + 10, screen_y), 4)
                pygame.draw.line(screen, BROWN, (screen_x - 8, screen_y - 5), (screen_x + 8, screen_y + 5), 3)
        
        elif self.building_type == 'trap':
            if self.triggered:
                # 已触发
                pygame.draw.circle(screen, (100, 100, 100), (screen_x, screen_y), 12)
                pygame.draw.lines(screen, (80, 80, 80), True,
                                 [(screen_x - 8, screen_y + 8), (screen_x, screen_y - 10), (screen_x + 8, screen_y + 8)], 3)
            else:
                # 未触发（隐藏一点）
                pygame.draw.circle(screen, (100, 100, 100), (screen_x, screen_y), 10)
                # 尖刺
                for angle in range(0, 360, 45):
                    rad = math.radians(angle)
                    end_x = screen_x + math.cos(rad) * 12
                    end_y = screen_y + math.sin(rad) * 12
                    pygame.draw.line(screen, (80, 80, 80), (screen_x, screen_y), (end_x, end_y), 2)
        
        else:
            # 基础形状
            pygame.draw.rect(screen, color,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height))
            pygame.draw.rect(screen, DARK_GRAY,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height), 2)
        
        # 血条（受损时）
        if self.health < self.max_health:
            bar_width = self.width
            bar_height = 4
            bar_x = screen_x - bar_width // 2
            bar_y = screen_y - self.height // 2 - 8
            
            pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
            health_width = int((self.health / self.max_health) * bar_width)
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, health_width, bar_height))
