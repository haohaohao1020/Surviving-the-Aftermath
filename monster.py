import pygame
import math
import random
from config import *

class Monster:
    def __init__(self, x, y, monster_type, game):
        self.x = x
        self.y = y
        self.monster_type = monster_type
        self.game = game
        
        # 获取怪物属性
        monster_data = MONSTER_TYPES.get(monster_type, MONSTER_TYPES['zombie'])
        self.max_health = monster_data['health']
        self.health = self.max_health
        self.damage = monster_data['damage']
        self.speed = monster_data['speed']
        self.sight_range = monster_data['sight_range']
        self.hearing_range = monster_data['hearing_range']
        
        # 应用难度乘数
        settings = DIFFICULTY_SETTINGS.get(game.difficulty, DIFFICULTY_SETTINGS['normal'])
        self.damage *= settings['monster_damage_multiplier']
        self.speed *= settings['monster_speed_multiplier']
        
        # 物理属性
        self.width = 20
        self.height = 20
        
        # AI状态
        self.state = 'patrol'  # patrol, chase, attack, flee, dead
        self.patrol_target = None
        self.patrol_timer = 0
        
        # 目标
        self.target = None
        
        # 攻击状态
        self.attack_cooldown = 0
        self.attack_range = 40
        
        # 受伤状态
        self.hit_timer = 0
        self.hit_flash = 0
        
        # 移动方向
        self.dx = 0
        self.dy = 0
        
        # 巡逻路线
        self.patrol_points = []
        self.current_patrol_index = 0
    
    def update(self):
        """更新怪物"""
        if self.state == 'dead':
            return
        
        # 更新计时器
        if self.hit_timer > 0:
            self.hit_timer -= 1
        if self.hit_flash > 0:
            self.hit_flash -= 1
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # 检查死亡
        if self.health <= 0:
            self.state = 'dead'
            self.drop_loot()
            return
        
        # AI行为
        if self.game.player:
            player = self.game.player
            
            # 计算到玩家的距离
            dx = player.x - self.x
            dy = player.y - self.y
            distance = math.sqrt(dx**2 + dy**2)
            
            # 检查是否能看到或听到玩家
            can_see = distance < self.sight_range
            can_hear = distance < self.hearing_range
            
            # 夜间和天气影响视野
            time_percent = self.game.day_time / DAY_LENGTH
            is_night = time_percent > NIGHT_START
            
            if is_night:
                # 夜间怪物视野更好
                can_see = distance < self.sight_range * 1.5
            
            # 天气影响
            if self.game.current_weather in ['light_rain', 'heavy_rain']:
                can_hear = distance < self.hearing_range * 0.7
            elif self.game.current_weather == 'foggy':
                can_see = distance < self.sight_range * 0.5
            
            # 草丛隐身检测
            if self.game.map:
                tile_x = int(player.x // TILE_SIZE)
                tile_y = int(player.y // TILE_SIZE)
                if 0 <= tile_x < self.game.map.tile_width and 0 <= tile_y < self.game.map.tile_height:
                    terrain = self.game.map.terrain[tile_x][tile_y]
                    if terrain == 'forest' and distance > 100:
                        can_see = False
            
            # 状态机
            if self.state == 'patrol':
                if can_see or can_hear:
                    self.state = 'chase'
                    self.target = player
                else:
                    self.patrol()
            
            elif self.state == 'chase':
                if distance > self.sight_range * 2:
                    # 失去目标
                    self.state = 'patrol'
                    self.target = None
                elif distance < self.attack_range:
                    # 进入攻击范围
                    self.state = 'attack'
                else:
                    # 继续追逐
                    self.chase_player()
            
            elif self.state == 'attack':
                if distance > self.attack_range * 1.5:
                    self.state = 'chase'
                else:
                    self.attack_player()
            
            elif self.state == 'flee':
                # 受伤逃跑
                self.flee()
                if self.hit_timer == 0:
                    self.state = 'patrol'
    
    def patrol(self):
        """巡逻行为"""
        self.patrol_timer -= 1
        
        if self.patrol_timer <= 0 or not self.patrol_target:
            # 选择新的巡逻目标
            angle = random.random() * math.pi * 2
            distance = random.randint(50, 200)
            self.patrol_target = (
                self.x + math.cos(angle) * distance,
                self.y + math.sin(angle) * distance
            )
            self.patrol_timer = random.randint(60, 180)
        
        # 移向目标
        if self.patrol_target:
            dx = self.patrol_target[0] - self.x
            dy = self.patrol_target[1] - self.y
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance > 5:
                self.dx = (dx / distance) * self.speed * 0.5
                self.dy = (dy / distance) * self.speed * 0.5
            else:
                self.patrol_timer = 0
        
        # 应用移动
        self.apply_movement()
    
    def chase_player(self):
        """追逐玩家"""
        if not self.target:
            return
        
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            self.dx = (dx / distance) * self.speed
            self.dy = (dy / distance) * self.speed
        
        self.apply_movement()
    
    def attack_player(self):
        """攻击玩家"""
        if self.attack_cooldown > 0:
            return
        
        if not self.target:
            return
        
        # 面对玩家
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance < self.attack_range:
            # 攻击！
            if self.target.take_damage(self.damage):
                # 击中
                self.attack_cooldown = 60
                
                # 击退玩家（简化）
                if distance > 0:
                    knockback = 10
                    self.target.x -= (dx / distance) * knockback
                    self.target.y -= (dy / distance) * knockback
    
    def flee(self):
        """逃跑"""
        if not self.target:
            return
        
        dx = self.x - self.target.x
        dy = self.y - self.target.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            self.dx = (dx / distance) * self.speed * 1.5
            self.dy = (dy / distance) * self.speed * 1.5
        
        self.apply_movement()
    
    def apply_movement(self):
        """应用移动"""
        # 尝试水平移动
        new_x = self.x + self.dx
        if not self.check_collision(new_x, self.y):
            self.x = new_x
        
        # 尝试垂直移动
        new_y = self.y + self.dy
        if not self.check_collision(self.x, new_y):
            self.y = new_y
        
        # 限制在地图范围内
        self.x = max(self.width // 2, min(MAP_WIDTH - self.width // 2, self.x))
        self.y = max(self.height // 2, min(MAP_HEIGHT - self.height // 2, self.y))
    
    def check_collision(self, x, y):
        """检查碰撞"""
        # 检查地图地形碰撞
        if self.game.map:
            tile_x = int(x // TILE_SIZE)
            tile_y = int(y // TILE_SIZE)
            if self.game.map.is_solid(tile_x, tile_y):
                return True
        
        # 检查建筑碰撞
        for building in self.game.buildings:
            if self.rect_collision(x, y, self.width, self.height,
                                   building.x, building.y, building.width, building.height):
                return True
        
        # 检查其他怪物碰撞（简化：只检查玩家）
        if self.game.player:
            if self.rect_collision(x, y, self.width, self.height,
                                   self.game.player.x, self.game.player.y,
                                   self.game.player.width, self.game.player.height):
                return False  # 允许和玩家碰撞
        
        return False
    
    def rect_collision(self, x1, y1, w1, h1, x2, y2, w2, h2):
        """矩形碰撞检测"""
        return (x1 - w1//2 < x2 + w2//2 and
                x1 + w1//2 > x2 - w2//2 and
                y1 - h1//2 < y2 + h2//2 and
                y1 + h1//2 > y2 - h2//2)
    
    def take_damage(self, damage):
        """受到伤害"""
        self.health -= damage
        self.hit_timer = 30
        self.hit_flash = 5
        
        # 低血量时逃跑
        if self.health < self.max_health * 0.3 and self.monster_type != 'boss':
            self.state = 'flee'
        
        return True
    
    def drop_loot(self):
        """掉落物品"""
        from item import Item
        
        loot_table = {
            'zombie': [
                ('cloth', 1, 0.5),
                ('scrap', 1, 0.3),
                ('raw_meat', 1, 0.2)
            ],
            'wolf': [
                ('raw_meat', 2, 0.8),
                ('vine', 1, 0.3)
            ],
            'mutant': [
                ('raw_meat', 2, 0.6),
                ('iron', 1, 0.3),
                ('scrap', 2, 0.4)
            ],
            'night_elite': [
                ('iron', 2, 0.7),
                ('bullet', 3, 0.4),
                ('antibiotic', 1, 0.3)
            ],
            'boss': [
                ('iron', 5, 1.0),
                ('bullet', 10, 1.0),
                ('gun', 1, 0.5),
                ('canned_food', 5, 1.0),
                ('antibiotic', 3, 1.0)
            ]
        }
        
        loot = loot_table.get(self.monster_type, [])
        
        for item_name, count, chance in loot:
            if random.random() < chance:
                # 随机位置散开
                angle = random.random() * math.pi * 2
                distance = random.randint(10, 30)
                x = self.x + math.cos(angle) * distance
                y = self.y + math.sin(angle) * distance
                
                item = Item(x, y, item_name, count)
                self.game.items.append(item)
    
    def render(self, screen, camera):
        """渲染怪物"""
        if self.state == 'dead':
            return
        
        # 检查是否在迷雾中（已探索区域才显示）
        if self.game.fog and not self.game.fog.is_explored(self.x, self.y):
            return
        
        screen_x = int(self.x - camera.x)
        screen_y = int(self.y - camera.y)
        
        # 怪物颜色
        monster_colors = {
            'zombie': (100, 150, 100),
            'wolf': (150, 150, 150),
            'mutant': (150, 50, 150),
            'night_elite': (50, 50, 100),
            'boss': (200, 50, 50)
        }
        
        color = monster_colors.get(self.monster_type, (100, 100, 100))
        
        # 受伤闪烁
        if self.hit_flash > 0:
            color = WHITE
        
        # 绘制怪物
        if self.monster_type == 'boss':
            # Boss更大
            pygame.draw.circle(screen, color, (screen_x, screen_y), 25)
            pygame.draw.circle(screen, DARK_RED if self.monster_type == 'boss' else DARK_GRAY, 
                              (screen_x, screen_y), 25, 3)
        else:
            pygame.draw.circle(screen, color, (screen_x, screen_y), self.width // 2)
            pygame.draw.circle(screen, DARK_GRAY, (screen_x, screen_y), self.width // 2, 2)
        
        # 绘制眼睛（朝向）
        if self.game.player:
            dx = self.game.player.x - self.x
            dy = self.game.player.y - self.y
            if dx != 0 or dy != 0:
                angle = math.atan2(dy, dx)
                eye_distance = 5
                eye_x = screen_x + math.cos(angle) * eye_distance
                eye_y = screen_y + math.sin(angle) * eye_distance
                pygame.draw.circle(screen, RED, (int(eye_x), int(eye_y)), 3)
        
        # 绘制血条
        if self.health < self.max_health:
            bar_width = 30
            bar_height = 4
            bar_x = screen_x - bar_width // 2
            bar_y = screen_y - 20
            
            # 背景
            pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
            
            # 血量
            health_width = int((self.health / self.max_health) * bar_width)
            health_color = RED if self.health < self.max_health * 0.3 else GREEN
            pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, bar_height))
