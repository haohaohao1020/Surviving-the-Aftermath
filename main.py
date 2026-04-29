import pygame
import sys
import os
import math
import random

# 初始化pygame
pygame.init()

# 导入配置和模块
from config import *

class Game:
    def __init__(self):
        # 设置显示
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("末日逃生 - Surviving the Aftermath")
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.game_state = 'menu'  # menu, playing, paused, game_over, victory
        self.difficulty = 'normal'
        
        # 游戏时间
        self.game_time = 0
        self.day = 1
        self.day_time = 0
        
        # 天气
        self.current_weather = 'sunny'
        self.weather_transition_timer = 0
        
        # 事件
        self.events = []
        self.horde_day = HORDE_INTERVAL
        
        # 初始化字体
        self.fonts = {
            'small': pygame.font.Font(None, 20),
            'medium': pygame.font.Font(None, 36),
            'large': pygame.font.Font(None, 48),
            'title': pygame.font.Font(None, 72)
        }
        
        # 加载模块
        self.player = None
        self.map = None
        self.monsters = []
        self.buildings = []
        self.items = []
        self.fog = None
        self.camera = None
        
    def run(self):
        """主游戏循环"""
        while True:
            if self.game_state == 'menu':
                self.run_menu()
            elif self.game_state == 'playing':
                self.run_game()
            elif self.game_state == 'paused':
                self.run_pause()
            elif self.game_state == 'game_over':
                self.run_game_over()
            elif self.game_state == 'victory':
                self.run_victory()
    
    def run_menu(self):
        """主菜单"""
        while self.game_state == 'menu':
            self.screen.fill(DARK_GRAY)
            
            # 绘制标题
            title = self.fonts['title'].render("末日逃生", True, RED)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(title, title_rect)
            
            subtitle = self.fonts['medium'].render("Surviving the Aftermath", True, WHITE)
            subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
            self.screen.blit(subtitle, subtitle_rect)
            
            # 菜单按钮
            buttons = [
                {"text": "开始游戏", "action": "start", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 320, 200, 50)},
                {"text": "选择难度", "action": "difficulty", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 400, 200, 50)},
                {"text": "加载存档", "action": "load", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 480, 200, 50)},
                {"text": "退出游戏", "action": "quit", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 560, 200, 50)}
            ]
            
            # 显示当前难度
            difficulty_text = self.fonts['small'].render(f"当前难度: {self.difficulty}", True, YELLOW)
            difficulty_rect = difficulty_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
            self.screen.blit(difficulty_text, difficulty_rect)
            
            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    for button in buttons:
                        if button["rect"].collidepoint(event.pos):
                            if button["action"] == "start":
                                self.start_game()
                            elif button["action"] == "difficulty":
                                self.choose_difficulty()
                            elif button["action"] == "load":
                                self.load_game()
                            elif button["action"] == "quit":
                                pygame.quit()
                                sys.exit()
            
            # 绘制按钮
            for button in buttons:
                pygame.draw.rect(self.screen, GRAY, button["rect"], border_radius=5)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=5)
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=button["rect"].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)
    
    def choose_difficulty(self):
        """选择难度"""
        choosing = True
        while choosing:
            self.screen.fill(DARK_GRAY)
            
            title = self.fonts['large'].render("选择难度", True, WHITE)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(title, title_rect)
            
            difficulty_buttons = [
                {"text": "和平模式", "action": "peaceful", "description": "没有怪物，资源丰富", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - 150, 250, 300, 60)},
                {"text": "普通模式", "action": "normal", "description": "标准生存体验", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - 150, 350, 300, 60)},
                {"text": "噩梦模式", "action": "nightmare", "description": "极限生存挑战", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - 150, 450, 300, 60)},
                {"text": "返回", "action": "back", "description": "", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 560, 200, 50)}
            ]
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    for button in difficulty_buttons:
                        if button["rect"].collidepoint(event.pos):
                            if button["action"] == "back":
                                choosing = False
                            else:
                                self.difficulty = button["action"]
                                choosing = False
            
            # 绘制按钮
            for button in difficulty_buttons:
                color = GREEN if button["action"] == self.difficulty else GRAY
                pygame.draw.rect(self.screen, color, button["rect"], border_radius=5)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=5)
                
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=(button["rect"].centerx, button["rect"].centery - 10))
                self.screen.blit(text, text_rect)
                
                if button["description"]:
                    desc = self.fonts['small'].render(button["description"], True, LIGHT_GRAY)
                    desc_rect = desc.get_rect(center=(button["rect"].centerx, button["rect"].centery + 15))
                    self.screen.blit(desc, desc_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)
    
    def start_game(self):
        """开始新游戏"""
        # 导入模块
        from player import Player
        from game_map import GameMap
        from fog import FogSystem
        from camera import Camera
        
        # 初始化游戏对象
        self.player = Player(MAP_WIDTH // 2, MAP_HEIGHT // 2, self)
        self.map = GameMap(self)
        self.fog = FogSystem(self)
        self.camera = Camera()
        
        # 重置时间
        self.game_time = 0
        self.day = 1
        self.day_time = 0
        self.current_weather = 'sunny'
        self.monsters = []
        self.buildings = []
        self.items = []
        
        # 初始化地图资源和怪物
        self.map.initialize_map()
        
        # 进入游戏状态
        self.game_state = 'playing'
    
    def load_game(self):
        """加载存档"""
        try:
            from save_load import SaveManager
            save_manager = SaveManager(self)
            if save_manager.load_game():
                self.game_state = 'playing'
        except Exception as e:
            print(f"加载存档失败: {e}")
    
    def run_game(self):
        """游戏主循环"""
        while self.game_state == 'playing':
            # 处理事件
            self.handle_events()
            
            # 更新游戏
            self.update()
            
            # 渲染
            self.render()
            
            # 控制帧率
            self.clock.tick(FPS)
    
    def handle_events(self):
        """处理输入事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game_state = 'paused'
                elif event.key == pygame.K_TAB:
                    if self.player:
                        self.player.toggle_inventory()
                elif event.key == pygame.K_c:
                    if self.player:
                        self.player.toggle_crafting()
                elif event.key == pygame.K_b:
                    if self.player:
                        self.player.toggle_building()
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6]:
                    if self.player:
                        slot = event.key - pygame.K_1
                        self.player.select_hotbar_slot(slot)
            
            # 玩家输入处理
            if self.player:
                self.player.handle_event(event)
    
    def update(self):
        """更新游戏状态"""
        # 更新时间
        self.game_time += 1
        self.day_time += 1
        if self.day_time >= DAY_LENGTH:
            self.day_time = 0
            self.day += 1
            # 检查尸潮
            if self.day >= self.horde_day:
                self.trigger_horde()
                self.horde_day += HORDE_INTERVAL
        
        # 更新天气
        self.update_weather()
        
        # 更新玩家
        if self.player:
            self.player.update()
        
        # 更新怪物
        for monster in self.monsters[:]:
            monster.update()
        
        # 更新建筑
        for building in self.buildings[:]:
            building.update()
        
        # 更新地图
        if self.map:
            self.map.update()
        
        # 更新迷雾
        if self.fog:
            self.fog.update()
        
        # 更新相机跟随玩家
        if self.player and self.camera:
            target_camera_x = self.player.x - SCREEN_WIDTH // 2
            target_camera_y = self.player.y - SCREEN_HEIGHT // 2
            self.camera.update(target_camera_x, target_camera_y)
        
        # 检查游戏结束条件
        if self.player and self.player.health <= 0:
            self.game_state = 'game_over'
    
    def update_weather(self):
        """更新天气"""
        self.weather_transition_timer += 1
        if self.weather_transition_timer > 300:  # 5秒后可能改变天气
            import random
            if random.random() < WEATHER_TRANSITION_CHANCE:
                new_weather = random.choice(WEATHER_TYPES)
                if new_weather != self.current_weather:
                    self.current_weather = new_weather
                    self.weather_transition_timer = 0
    
    def trigger_horde(self):
        """触发尸潮"""
        import random
        from monster import Monster
        
        # 生成大量怪物
        horde_size = 10 + self.day * 2
        
        for _ in range(horde_size):
            # 在玩家周围随机位置生成
            angle = random.random() * 3.14159 * 2
            distance = 500 + random.random() * 200
            x = self.player.x + math.cos(angle) * distance
            y = self.player.y + math.sin(angle) * distance
            
            # 确保在地图范围内
            x = max(0, min(MAP_WIDTH - 1, x))
            y = max(0, min(MAP_HEIGHT - 1, y))
            
            # 创建怪物
            monster_type = 'night_elite' if random.random() < 0.3 else 'zombie'
            monster = Monster(x, y, monster_type, self)
            self.monsters.append(monster)
        
        # 添加事件通知
        self.events.append({
            'type': 'horde',
            'message': f"警告！第 {self.day} 天尸潮来袭！",
            'duration': 300
        })
    
    def render(self):
        """渲染游戏画面"""
        # 清除屏幕
        self.screen.fill(BLACK)
        
        # 渲染地图
        if self.map:
            self.map.render(self.screen, self.camera)
        
        # 渲染建筑
        for building in self.buildings:
            building.render(self.screen, self.camera)
        
        # 渲染物品
        for item in self.items:
            item.render(self.screen, self.camera)
        
        # 渲染怪物
        for monster in self.monsters:
            monster.render(self.screen, self.camera)
        
        # 渲染玩家
        if self.player:
            self.player.render(self.screen, self.camera)
        
        # 渲染迷雾
        if self.fog:
            self.fog.render(self.screen, self.camera)
        
        # 渲染UI
        self.render_ui()
        
        # 渲染事件通知
        self.render_events()
        
        # 更新显示
        pygame.display.flip()
    
    def render_ui(self):
        """渲染UI界面"""
        if not self.player:
            return
        
        # 生存属性条
        attributes = [
            {'name': '生命值', 'value': self.player.health, 'max': PLAYER_MAX_HEALTH, 'color': RED},
            {'name': '饥饿值', 'value': self.player.hunger, 'max': PLAYER_MAX_HUNGER, 'color': ORANGE},
            {'name': '口渴值', 'value': self.player.thirst, 'max': PLAYER_MAX_THIRST, 'color': BLUE},
            {'name': '体力值', 'value': self.player.stamina, 'max': PLAYER_MAX_STAMINA, 'color': GREEN},
            {'name': '体温', 'value': self.player.temperature, 'max': PLAYER_MAX_TEMPERATURE, 'color': YELLOW},
            {'name': '感染值', 'value': self.player.infection, 'max': PLAYER_MAX_INFECTION, 'color': PURPLE}
        ]
        
        # 绘制属性条
        for i, attr in enumerate(attributes):
            x = 10
            y = 10 + i * 35
            width = 200
            height = 25
            
            # 背景
            pygame.draw.rect(self.screen, DARK_GRAY, (x, y, width, height))
            
            # 填充
            fill_width = int((attr['value'] / attr['max']) * (width - 4))
            pygame.draw.rect(self.screen, attr['color'], (x + 2, y + 2, fill_width, height - 4))
            
            # 文本
            text = f"{attr['name']}: {int(attr['value'])}/{attr['max']}"
            text_surface = self.fonts['small'].render(text, True, WHITE)
            self.screen.blit(text_surface, (x + 5, y + 5))
        
        # 天数和时间
        day_text = f"第 {self.day} 天"
        time_percent = self.day_time / DAY_LENGTH
        is_night = time_percent > NIGHT_START
        
        time_text = "夜晚" if is_night else "白天"
        day_surface = self.fonts['medium'].render(day_text, True, WHITE)
        time_surface = self.fonts['small'].render(time_text, True, LIGHT_BLUE if is_night else YELLOW)
        
        self.screen.blit(day_surface, (SCREEN_WIDTH - 150, 10))
        self.screen.blit(time_surface, (SCREEN_WIDTH - 150, 45))
        
        # 天气
        weather_texts = {
            'sunny': '晴天',
            'cloudy': '阴天',
            'light_rain': '小雨',
            'heavy_rain': '暴雨',
            'foggy': '大雾'
        }
        weather_surface = self.fonts['small'].render(f"天气: {weather_texts.get(self.current_weather, '未知')}", True, WHITE)
        self.screen.blit(weather_surface, (SCREEN_WIDTH - 150, 70))
        
        # 快捷栏
        hotbar_y = SCREEN_HEIGHT - 60
        slot_size = 50
        hotbar_start_x = (SCREEN_WIDTH - (6 * slot_size)) // 2
        
        for i in range(6):
            x = hotbar_start_x + i * slot_size
            pygame.draw.rect(self.screen, DARK_GRAY, (x, hotbar_y, slot_size, slot_size))
            pygame.draw.rect(self.screen, WHITE if i == self.player.selected_hotbar_slot else GRAY, 
                            (x, hotbar_y, slot_size, slot_size), 2)
            
            # 显示物品
            if i < len(self.player.hotbar) and self.player.hotbar[i]:
                item = self.player.hotbar[i]
                item_name = self.fonts['small'].render(item['name'][:2], True, WHITE)
                self.screen.blit(item_name, (x + 15, hotbar_y + 15))
                
                if item.get('count', 1) > 1:
                    count_text = self.fonts['small'].render(str(item['count']), True, WHITE)
                    self.screen.blit(count_text, (x + 30, hotbar_y + 30))
        
        # 渲染玩家打开的界面（背包、合成、建造）
        if self.player.show_inventory:
            self.render_inventory()
        if self.player.show_crafting:
            self.render_crafting()
        if self.player.show_building:
            self.render_building()
    
    def render_inventory(self):
        """渲染背包界面"""
        # 背景
        inv_width = 400
        inv_height = 450
        inv_x = (SCREEN_WIDTH - inv_width) // 2
        inv_y = (SCREEN_HEIGHT - inv_height) // 2
        
        pygame.draw.rect(self.screen, DARK_GRAY, (inv_x, inv_y, inv_width, inv_height))
        pygame.draw.rect(self.screen, WHITE, (inv_x, inv_y, inv_width, inv_height), 2)
        
        # 标题
        title = self.fonts['medium'].render("背包", True, WHITE)
        self.screen.blit(title, (inv_x + 10, inv_y + 10))
        
        # 物品格子
        slot_size = 50
        for i in range(INVENTORY_SIZE):
            row = i // INVENTORY_COLS
            col = i % INVENTORY_COLS
            x = inv_x + 50 + col * (slot_size + 5)
            y = inv_y + 60 + row * (slot_size + 5)
            
            pygame.draw.rect(self.screen, GRAY, (x, y, slot_size, slot_size))
            pygame.draw.rect(self.screen, DARK_GRAY, (x, y, slot_size, slot_size), 1)
            
            # 显示物品
            if i < len(self.player.inventory) and self.player.inventory[i]:
                item = self.player.inventory[i]
                item_name = self.fonts['small'].render(item['name'][:2], True, WHITE)
                self.screen.blit(item_name, (x + 15, y + 15))
                
                if item.get('count', 1) > 1:
                    count_text = self.fonts['small'].render(str(item['count']), True, WHITE)
                    self.screen.blit(count_text, (x + 30, y + 30))
    
    def render_crafting(self):
        """渲染合成界面"""
        craft_width = 500
        craft_height = 400
        craft_x = (SCREEN_WIDTH - craft_width) // 2
        craft_y = (SCREEN_HEIGHT - craft_height) // 2
        
        pygame.draw.rect(self.screen, DARK_GRAY, (craft_x, craft_y, craft_width, craft_height))
        pygame.draw.rect(self.screen, WHITE, (craft_x, craft_y, craft_width, craft_height), 2)
        
        title = self.fonts['medium'].render("合成", True, WHITE)
        self.screen.blit(title, (craft_x + 10, craft_y + 10))
        
        # 显示配方列表
        y_offset = 60
        for i, (item_name, recipe) in enumerate(CRAFTING_RECIPES.items()):
            if y_offset > craft_height - 50:
                break
            
            # 检查是否可以合成
            can_craft = True
            for material, count in recipe.items():
                if not self.player.has_item(material, count):
                    can_craft = False
                    break
            
            color = GREEN if can_craft else GRAY
            recipe_text = f"{item_name}: {', '.join([f'{k} x{v}' for k, v in recipe.items()])}"
            text_surface = self.fonts['small'].render(recipe_text, True, color)
            self.screen.blit(text_surface, (craft_x + 20, craft_y + y_offset))
            
            y_offset += 30
    
    def render_building(self):
        """渲染建造界面"""
        build_width = 500
        build_height = 450
        build_x = (SCREEN_WIDTH - build_width) // 2
        build_y = (SCREEN_HEIGHT - build_height) // 2
        
        pygame.draw.rect(self.screen, DARK_GRAY, (build_x, build_y, build_width, build_height))
        pygame.draw.rect(self.screen, WHITE, (build_x, build_y, build_width, build_height), 2)
        
        title = self.fonts['medium'].render("建造", True, WHITE)
        self.screen.blit(title, (build_x + 10, build_y + 10))
        
        # 显示建筑列表
        y_offset = 60
        for i, (building_name, info) in enumerate(BUILDING_TYPES.items()):
            if y_offset > build_height - 50:
                break
            
            # 检查是否可以建造
            can_build = True
            for material, count in info['cost'].items():
                if not self.player.has_item(material, count):
                    can_build = False
                    break
            
            color = GREEN if can_build else GRAY
            build_text = f"{building_name}: {', '.join([f'{k} x{v}' for k, v in info['cost'].items()])} (HP:{info['health']})"
            text_surface = self.fonts['small'].render(build_text, True, color)
            self.screen.blit(text_surface, (build_x + 20, build_y + y_offset))
            
            y_offset += 30
    
    def render_events(self):
        """渲染事件通知"""
        # 移除过期事件
        for event in self.events[:]:
            event['duration'] -= 1
            if event['duration'] <= 0:
                self.events.remove(event)
        
        # 渲染当前事件
        y_offset = 150
        for event in self.events:
            text_surface = self.fonts['medium'].render(event['message'], True, RED)
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text_surface, text_rect)
            y_offset += 40
    
    def run_pause(self):
        """暂停菜单"""
        while self.game_state == 'paused':
            self.screen.fill(DARK_GRAY)
            
            title = self.fonts['large'].render("游戏暂停", True, WHITE)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(title, title_rect)
            
            buttons = [
                {"text": "继续游戏", "action": "resume", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 250, 200, 50)},
                {"text": "保存游戏", "action": "save", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 330, 200, 50)},
                {"text": "返回主菜单", "action": "menu", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 410, 200, 50)},
                {"text": "退出游戏", "action": "quit", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 490, 200, 50)}
            ]
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.game_state = 'playing'
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    for button in buttons:
                        if button["rect"].collidepoint(event.pos):
                            if button["action"] == "resume":
                                self.game_state = 'playing'
                            elif button["action"] == "save":
                                self.save_game()
                            elif button["action"] == "menu":
                                self.game_state = 'menu'
                            elif button["action"] == "quit":
                                pygame.quit()
                                sys.exit()
            
            # 绘制按钮
            for button in buttons:
                pygame.draw.rect(self.screen, GRAY, button["rect"], border_radius=5)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=5)
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=button["rect"].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)
    
    def save_game(self):
        """保存游戏"""
        try:
            from save_load import SaveManager
            save_manager = SaveManager(self)
            save_manager.save_game()
            self.events.append({
                'type': 'save',
                'message': "游戏已保存",
                'duration': 120
            })
        except Exception as e:
            print(f"保存失败: {e}")
    
    def run_game_over(self):
        """游戏结束界面"""
        while self.game_state == 'game_over':
            self.screen.fill(BLACK)
            
            title = self.fonts['large'].render("你死了", True, RED)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(title, title_rect)
            
            stats_text = f"生存天数: {self.day} 天"
            stats_surface = self.fonts['medium'].render(stats_text, True, WHITE)
            stats_rect = stats_surface.get_rect(center=(SCREEN_WIDTH // 2, 250))
            self.screen.blit(stats_surface, stats_rect)
            
            buttons = [
                {"text": "重新开始", "action": "restart", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 350, 200, 50)},
                {"text": "返回主菜单", "action": "menu", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 430, 200, 50)}
            ]
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    for button in buttons:
                        if button["rect"].collidepoint(event.pos):
                            if button["action"] == "restart":
                                self.start_game()
                            elif button["action"] == "menu":
                                self.game_state = 'menu'
            
            # 绘制按钮
            for button in buttons:
                pygame.draw.rect(self.screen, GRAY, button["rect"], border_radius=5)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=5)
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=button["rect"].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)
    
    def run_victory(self):
        """胜利界面"""
        while self.game_state == 'victory':
            self.screen.fill(BLACK)
            
            title = self.fonts['large'].render("恭喜！你存活下来了！", True, GREEN)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(title, title_rect)
            
            stats_text = f"最终生存天数: {self.day} 天"
            stats_surface = self.fonts['medium'].render(stats_text, True, WHITE)
            stats_rect = stats_surface.get_rect(center=(SCREEN_WIDTH // 2, 250))
            self.screen.blit(stats_surface, stats_rect)
            
            buttons = [
                {"text": "再来一局", "action": "restart", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 350, 200, 50)},
                {"text": "返回主菜单", "action": "menu", "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, 430, 200, 50)}
            ]
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    for button in buttons:
                        if button["rect"].collidepoint(event.pos):
                            if button["action"] == "restart":
                                self.start_game()
                            elif button["action"] == "menu":
                                self.game_state = 'menu'
            
            # 绘制按钮
            for button in buttons:
                pygame.draw.rect(self.screen, GRAY, button["rect"], border_radius=5)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=5)
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=button["rect"].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()
