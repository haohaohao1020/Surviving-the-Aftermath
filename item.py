import pygame
import math
from config import *

class Item:
    def __init__(self, x, y, item_name, count=1):
        self.x = x
        self.y = y
        self.item_name = item_name
        self.count = count
        
        # 物品信息
        self.item_info = ITEM_TYPES.get(item_name, {})
        self.item_type = self.item_info.get('type', 'misc')
        
        # 可采集标志
        self.is_collectible = True
        
        # 物理属性
        self.width = 16
        self.height = 16
        
        # 浮动动画
        self.float_offset = 0
        self.float_speed = 0.05
        self.float_phase = 0
        
        # 闪烁（吸引注意）
        self.blink_timer = 0
        self.blink_rate = 60
    
    def update(self):
        """更新物品"""
        # 浮动动画
        self.float_phase += self.float_speed
        self.float_offset = math.sin(self.float_phase) * 3
        
        # 闪烁
        self.blink_timer += 1
    
    def render(self, screen, camera):
        """渲染物品"""
        screen_x = int(self.x - camera.x)
        screen_y = int(self.y - camera.y + self.float_offset)
        
        # 闪烁效果
        if self.blink_timer % self.blink_rate < self.blink_rate // 2:
            # 绘制物品图标（简单的彩色方块）
            item_colors = {
                # 食物
                'berry': RED,
                'raw_meat': (200, 100, 100),
                'cooked_meat': (150, 75, 0),
                'canned_food': (180, 180, 180),
                
                # 饮品
                'dirty_water': (100, 100, 200),
                'clean_water': LIGHT_BLUE,
                'soda': (255, 150, 0),
                
                # 药品
                'bandage': WHITE,
                'antibiotic': (200, 255, 200),
                'painkiller': (255, 200, 200),
                'herb': (100, 200, 100),
                
                # 建材
                'wood': BROWN,
                'stone': GRAY,
                'iron': (150, 150, 150),
                'vine': (0, 150, 0),
                'cloth': (220, 220, 220),
                'scrap': (100, 100, 100),
                
                # 工具
                'stone_axe': (150, 100, 50),
                'iron_axe': (180, 180, 180),
                'stone_pickaxe': (150, 100, 50),
                'iron_pickaxe': (180, 180, 180),
                
                # 武器
                'wooden_club': BROWN,
                'iron_sword': (200, 200, 200),
                'bow': (150, 100, 50),
                'gun': (80, 80, 80),
                
                # 弹药
                'arrow': (200, 150, 100),
                'bullet': (150, 150, 150),
                
                # 种子
                'seed': (200, 180, 100)
            }
            
            color = item_colors.get(self.item_name, YELLOW)
            
            # 绘制物品
            pygame.draw.rect(screen, color,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height))
            pygame.draw.rect(screen, WHITE,
                            (screen_x - self.width // 2, screen_y - self.height // 2,
                             self.width, self.height), 1)
            
            # 显示数量（如果多于1）
            if self.count > 1:
                font = pygame.font.Font(None, 16)
                count_text = font.render(str(self.count), True, WHITE)
                screen.blit(count_text, (screen_x + 2, screen_y + 2))
