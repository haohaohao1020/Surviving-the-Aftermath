import pygame
import random
import math
from config import *

class GameMap:
    def __init__(self, game):
        self.game = game
        self.width = MAP_WIDTH
        self.height = MAP_HEIGHT
        
        # 计算地图格子数量
        self.tile_width = int(self.width // TILE_SIZE)
        self.tile_height = int(self.height // TILE_SIZE)
        
        # 地形数据
        self.terrain = [[0 for _ in range(self.tile_height)] for _ in range(self.tile_width)]
        self.terrain_colors = [[TERRAIN_COLORS['grass'] for _ in range(self.tile_height)] for _ in range(self.tile_width)]
        
        # 资源数据
        self.resources = [[None for _ in range(self.tile_height)] for _ in range(self.tile_width)]
        
        # 碰撞数据
        self.solid = [[False for _ in range(self.tile_height)] for _ in range(self.tile_width)]
        
        # 可采集物品列表
        self.collectible_items = []
    
    def initialize_map(self):
        """初始化地图"""
        # 生成地形
        self.generate_terrain()
        
        # 生成资源
        self.generate_resources()
        
        # 生成初始怪物
        self.generate_initial_monsters()
        
        # 生成地面物品
        self.generate_ground_items()
    
    def generate_terrain(self):
        """生成地形 - 使用简单的噪声算法"""
        import random
        
        # 生成基础噪声
        noise = self.generate_noise(self.tile_width, self.tile_height, 4)
        
        # 根据噪声值生成地形
        for x in range(self.tile_width):
            for y in range(self.tile_height):
                value = noise[x][y]
                
                # 水
                if value < 0.3:
                    self.terrain[x][y] = 'water'
                    self.terrain_colors[x][y] = TERRAIN_COLORS['water']
                    self.solid[x][y] = True
                
                # 沙地/沙滩
                elif value < 0.35:
                    self.terrain[x][y] = 'sand'
                    self.terrain_colors[x][y] = TERRAIN_COLORS['sand']
                
                # 草地
                elif value < 0.55:
                    self.terrain[x][y] = 'grass'
                    self.terrain_colors[x][y] = TERRAIN_COLORS['grass']
                
                # 森林
                elif value < 0.7:
                    self.terrain[x][y] = 'forest'
                    self.terrain_colors[x][y] = TERRAIN_COLORS['forest']
                
                # 岩石/山地
                elif value < 0.85:
                    self.terrain[x][y] = 'rock'
                    self.terrain_colors[x][y] = TERRAIN_COLORS['rock']
                    self.solid[x][y] = True
                
                # 建筑区域（随机生成城镇）
                else:
                    # 随机决定是建筑还是废墟
                    if random.random() < 0.3:
                        self.terrain[x][y] = 'building'
                        self.terrain_colors[x][y] = TERRAIN_COLORS['building']
                        self.solid[x][y] = True
                    elif random.random() < 0.2:
                        self.terrain[x][y] = 'ruins'
                        self.terrain_colors[x][y] = TERRAIN_COLORS['ruins']
                    else:
                        self.terrain[x][y] = 'road'
                        self.terrain_colors[x][y] = TERRAIN_COLORS['road']
        
        # 确保玩家起始位置是安全的
        center_x = self.tile_width // 2
        center_y = self.tile_height // 2
        for dx in range(-5, 6):
            for dy in range(-5, 6):
                x = center_x + dx
                y = center_y + dy
                if 0 <= x < self.tile_width and 0 <= y < self.tile_height:
                    self.terrain[x][y] = 'grass'
                    self.terrain_colors[x][y] = TERRAIN_COLORS['grass']
                    self.solid[x][y] = False
    
    def generate_noise(self, width, height, octaves):
        """生成简单的噪声"""
        import random
        
        # 创建基础随机数组
        base = [[random.random() for _ in range(height)] for _ in range(width)]
        
        # 多倍频叠加
        noise = [[0.0 for _ in range(height)] for _ in range(width)]
        
        for octave in range(1, octaves + 1):
            scale = 2 ** octave
            weight = 1.0 / octave
            
            for x in range(width):
                for y in range(height):
                    # 双线性插值
                    x0 = (x // scale) * scale
                    y0 = (y // scale) * scale
                    x1 = min(x0 + scale, width - 1)
                    y1 = min(y0 + scale, height - 1)
                    
                    fx = (x - x0) / scale if scale > 0 else 0
                    fy = (y - y0) / scale if scale > 0 else 0
                    
                    # 四个角的值
                    v00 = base[x0][y0]
                    v10 = base[x1][y0]
                    v01 = base[x0][y1]
                    v11 = base[x1][y1]
                    
                    # 双线性插值
                    v0 = v00 * (1 - fx) + v10 * fx
                    v1 = v01 * (1 - fx) + v11 * fx
                    v = v0 * (1 - fy) + v1 * fy
                    
                    noise[x][y] += v * weight
        
        # 归一化
        min_val = min(min(row) for row in noise)
        max_val = max(max(row) for row in noise)
        
        if max_val - min_val > 0:
            for x in range(width):
                for y in range(height):
                    noise[x][y] = (noise[x][y] - min_val) / (max_val - min_val)
        
        return noise
    
    def generate_resources(self):
        """生成地图资源"""
        import random
        
        for x in range(self.tile_width):
            for y in range(self.tile_height):
                terrain = self.terrain[x][y]
                
                # 森林中有树木
                if terrain == 'forest':
                    if random.random() < 0.7:
                        self.resources[x][y] = {
                            'type': 'tree',
                            'health': 100
                        }
                        self.solid[x][y] = True
                
                # 岩石区域有石头资源
                elif terrain == 'rock':
                    if random.random() < 0.5:
                        self.resources[x][y] = {
                            'type': 'rock',
                            'health': 150
                        }
                
                # 草地有浆果和藤蔓
                elif terrain == 'grass':
                    if random.random() < 0.1:
                        self.resources[x][y] = {
                            'type': 'berry',
                            'health': 50
                        }
                    elif random.random() < 0.05:
                        self.resources[x][y] = {
                            'type': 'vine',
                            'health': 30
                        }
                    elif random.random() < 0.03:
                        self.resources[x][y] = {
                            'type': 'stone',
                            'health': 50
                        }
                
                # 废墟和建筑中有高级资源
                elif terrain in ['building', 'ruins']:
                    if random.random() < 0.3:
                        # 建筑可以被搜刮
                        self.resources[x][y] = {
                            'type': 'house',
                            'health': 200,
                            'loot': self.generate_house_loot()
                        }
    
    def generate_house_loot(self):
        """生成房屋搜刮物品"""
        import random
        
        loot = []
        
        # 常见物品
        common_items = ['berry', 'cloth', 'scrap', 'seed', 'herb']
        # 稀有物品
        rare_items = ['canned_food', 'soda', 'clean_water', 'bandage', 'antibiotic']
        # 非常稀有
        epic_items = ['bullet', 'iron', 'gun']
        
        # 随机生成物品
        for _ in range(random.randint(2, 5)):
            roll = random.random()
            if roll < 0.6:
                item = random.choice(common_items)
            elif roll < 0.9:
                item = random.choice(rare_items)
            else:
                item = random.choice(epic_items)
            
            count = random.randint(1, 3)
            loot.append({'name': item, 'count': count})
        
        return loot
    
    def generate_initial_monsters(self):
        """生成初始怪物"""
        import random
        from monster import Monster
        
        settings = DIFFICULTY_SETTINGS.get(self.game.difficulty, DIFFICULTY_SETTINGS['normal'])
        spawn_rate = settings['monster_spawn_rate']
        
        # 生成初始怪物
        num_monsters = int(50 * spawn_rate)
        
        for _ in range(num_monsters):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            
            # 避开玩家起始位置
            center_x = self.width // 2
            center_y = self.height // 2
            dist = math.sqrt((x - center_x)**2 + (y - center_y)**2)
            if dist < 300:
                continue
            
            # 检查是否在可通行地形
            tile_x = int(x // TILE_SIZE)
            tile_y = int(y // TILE_SIZE)
            if self.is_solid(tile_x, tile_y):
                continue
            
            # 决定怪物类型
            roll = random.random()
            if roll < 0.6:
                monster_type = 'zombie'
            elif roll < 0.8:
                monster_type = 'wolf'
            elif roll < 0.95:
                monster_type = 'mutant'
            else:
                monster_type = 'night_elite'
            
            monster = Monster(x, y, monster_type, self.game)
            self.game.monsters.append(monster)
    
    def generate_ground_items(self):
        """生成地面物品"""
        import random
        from item import Item
        
        settings = DIFFICULTY_SETTINGS.get(self.game.difficulty, DIFFICULTY_SETTINGS['normal'])
        resource_rate = settings['resource_spawn_rate']
        
        num_items = int(100 * resource_rate)
        
        for _ in range(num_items):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            
            # 随机物品
            common_items = ['stone', 'vine', 'berry', 'seed', 'herb']
            rare_items = ['wood', 'cloth', 'scrap']
            
            roll = random.random()
            if roll < 0.7:
                item_name = random.choice(common_items)
            else:
                item_name = random.choice(rare_items)
            
            item = Item(x, y, item_name, 1)
            self.game.items.append(item)
    
    def is_solid(self, tile_x, tile_y):
        """检查格子是否是固体"""
        if tile_x < 0 or tile_x >= self.tile_width or tile_y < 0 or tile_y >= self.tile_height:
            return True
        return self.solid[tile_x][tile_y]
    
    def has_resource(self, tile_x, tile_y):
        """检查格子是否有资源"""
        if tile_x < 0 or tile_x >= self.tile_width or tile_y < 0 or tile_y >= self.tile_height:
            return False
        return self.resources[tile_x][tile_y] is not None
    
    def get_resource_type(self, tile_x, tile_y):
        """获取资源类型"""
        if tile_x < 0 or tile_x >= self.tile_width or tile_y < 0 or tile_y >= self.tile_height:
            return None
        if self.resources[tile_x][tile_y]:
            return self.resources[tile_x][tile_y]['type']
        return None
    
    def remove_resource(self, tile_x, tile_y):
        """移除资源"""
        if 0 <= tile_x < self.tile_width and 0 <= tile_y < self.tile_height:
            resource = self.resources[tile_x][tile_y]
            if resource:
                # 如果是房屋，掉落物品
                if resource['type'] == 'house' and 'loot' in resource:
                    from item import Item
                    for loot_item in resource['loot']:
                        x = tile_x * TILE_SIZE + TILE_SIZE // 2
                        y = tile_y * TILE_SIZE + TILE_SIZE // 2
                        item = Item(x, y, loot_item['name'], loot_item['count'])
                        self.game.items.append(item)
                
                # 移除资源
                self.resources[tile_x][tile_y] = None
                
                # 移除树木的碰撞
                if resource['type'] == 'tree':
                    self.solid[tile_x][tile_y] = False
    
    def update(self):
        """更新地图"""
        # 可以添加动态地图元素更新
        pass
    
    def render(self, screen, camera):
        """渲染地图"""
        # 计算可见区域
        start_tile_x = max(0, int(camera.x // TILE_SIZE) - 1)
        start_tile_y = max(0, int(camera.y // TILE_SIZE) - 1)
        
        end_tile_x = min(self.tile_width, int((camera.x + SCREEN_WIDTH) // TILE_SIZE) + 2)
        end_tile_y = min(self.tile_height, int((camera.y + SCREEN_HEIGHT) // TILE_SIZE) + 2)
        
        # 绘制地形
        for x in range(start_tile_x, end_tile_x):
            for y in range(start_tile_y, end_tile_y):
                screen_x = int(x * TILE_SIZE - camera.x)
                screen_y = int(y * TILE_SIZE - camera.y)
                
                # 绘制地形背景
                pygame.draw.rect(screen, self.terrain_colors[x][y],
                                (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                
                # 绘制资源
                if self.resources[x][y]:
                    resource = self.resources[x][y]
                    resource_type = resource['type']
                    
                    center_x = screen_x + TILE_SIZE // 2
                    center_y = screen_y + TILE_SIZE // 2
                    
                    if resource_type == 'tree':
                        # 树干
                        pygame.draw.rect(screen, BROWN, (center_x - 3, center_y - 5, 6, 15))
                        # 树冠
                        pygame.draw.circle(screen, (0, 128, 0), (center_x, center_y - 10), 12)
                    
                    elif resource_type == 'rock':
                        pygame.draw.circle(screen, GRAY, (center_x, center_y), 10)
                        pygame.draw.circle(screen, DARK_GRAY, (center_x + 3, center_y - 3), 4)
                    
                    elif resource_type == 'berry':
                        pygame.draw.circle(screen, (0, 100, 0), (center_x, center_y), 8)
                        # 浆果
                        pygame.draw.circle(screen, RED, (center_x - 3, center_y - 3), 2)
                        pygame.draw.circle(screen, RED, (center_x + 3, center_y - 2), 2)
                        pygame.draw.circle(screen, RED, (center_x, center_y + 3), 2)
                    
                    elif resource_type == 'vine':
                        pygame.draw.line(screen, (0, 150, 0), (center_x - 8, center_y), (center_x + 8, center_y), 3)
                        pygame.draw.line(screen, (0, 150, 0), (center_x - 5, center_y - 5), (center_x + 5, center_y + 5), 3)
                    
                    elif resource_type == 'house':
                        # 简单的建筑轮廓
                        pygame.draw.rect(screen, DARK_GRAY, (screen_x + 2, screen_y + 2, TILE_SIZE - 4, TILE_SIZE - 4))
                        # 门
                        pygame.draw.rect(screen, BROWN, (center_x - 5, center_y + 5, 10, 11))
