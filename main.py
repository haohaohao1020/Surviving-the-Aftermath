import pygame
import sys
import os
import math
import random

# 初始化pygame
pygame.init()

# 导入配置和模块
from config import *

# 中文字体支持
def get_chinese_font(size):
    """获取支持中文的字体"""
    # Windows常见中文字体
    font_names = [
        'simhei',      # 黑体
        'msyh',         # 微软雅黑
        'simsun',       # 宋体
        'simkai',       # 楷体
        'mingliu',      # 细明体
        'msgothic',     # MS Gothic
    ]
    
    for font_name in font_names:
        try:
            font = pygame.font.SysFont(font_name, size)
            # 测试是否能渲染中文
            test = font.render("测试", True, WHITE)
            return font
        except:
            continue
    
    # 如果都失败了，尝试使用系统默认字体
    try:
        font_path = pygame.font.get_default_font()
        return pygame.font.Font(font_path, size)
    except:
        pass
    
    # 最后尝试使用None（默认字体）
    return pygame.font.Font(None, size)

class Game:
    def __init__(self):
        # 获取显示器信息
        self.info = pygame.display.Info()
        self.fullscreen = True
        
        # 设置显示模式 - 全屏
        if self.fullscreen:
            self.screen = pygame.display.set_mode(
                (self.info.current_w, self.info.current_h),
                pygame.FULLSCREEN
            )
            # 更新全局屏幕尺寸
            global SCREEN_WIDTH, SCREEN_HEIGHT
            SCREEN_WIDTH = self.info.current_w
            SCREEN_HEIGHT = self.info.current_h
        else:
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
        
        # 初始化字体（使用支持中文的字体）
        self.fonts = {
            'small': get_chinese_font(20),
            'medium': get_chinese_font(32),
            'large': get_chinese_font(48),
            'title': get_chinese_font(64)
        }
        
        # 加载模块
        self.player = None
        self.map = None
        self.monsters = []
        self.buildings = []
        self.items = []
        self.fog = None
        self.camera = None
        
        # 鼠标位置
        self.mouse_pos = (0, 0)
        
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
        # 背景动画
        background_offset = 0
        
        while self.game_state == 'menu':
            # 绘制渐变背景
            background_offset += 0.5
            for y in range(0, SCREEN_HEIGHT, 2):
                # 渐变效果
                color_value = int(50 + 20 * math.sin(background_offset * 0.02 + y * 0.01))
                pygame.draw.line(self.screen, (color_value, color_value // 2, color_value // 3),
                                (0, y), (SCREEN_WIDTH, y))
            
            # 绘制标题
            title = self.fonts['title'].render("末日逃生", True, RED)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
            self.screen.blit(title, title_rect)
            
            subtitle = self.fonts['medium'].render("Surviving the Aftermath", True, WHITE)
            subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 80))
            self.screen.blit(subtitle, subtitle_rect)
            
            # 菜单按钮 - 居中排列
            button_width = 250
            button_height = 60
            button_spacing = 20
            start_y = SCREEN_HEIGHT // 2 - (2 * button_height + button_spacing) // 2
            
            buttons = [
                {"text": "开始游戏", "action": "start", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y, button_width, button_height)},
                {"text": "选择难度", "action": "difficulty", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + button_height + button_spacing, button_width, button_height)},
                {"text": "加载存档", "action": "load", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + 2 * (button_height + button_spacing), button_width, button_height)},
                {"text": "退出游戏", "action": "quit", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + 3 * (button_height + button_spacing), button_width, button_height)}
            ]
            
            # 显示当前难度
            difficulty_names = {'peaceful': '和平模式', 'normal': '普通模式', 'nightmare': '噩梦模式'}
            difficulty_text = self.fonts['small'].render(f"当前难度: {difficulty_names.get(self.difficulty, self.difficulty)}", True, YELLOW)
            difficulty_rect = difficulty_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 120))
            self.screen.blit(difficulty_text, difficulty_rect)
            
            # 操作提示
            hint_text = self.fonts['small'].render("WASD移动 | 鼠标攻击/采集 | ESC暂停", True, LIGHT_GRAY)
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
            self.screen.blit(hint_text, hint_rect)
            
            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    elif event.key == pygame.K_RETURN:
                        self.start_game()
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
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse_pos = event.pos
            
            # 绘制按钮（带悬停效果）
            for button in buttons:
                # 悬停效果
                is_hover = button["rect"].collidepoint(self.mouse_pos)
                color = (100, 100, 100) if is_hover else GRAY
                border_color = YELLOW if is_hover else WHITE
                
                pygame.draw.rect(self.screen, color, button["rect"], border_radius=8)
                pygame.draw.rect(self.screen, border_color, button["rect"], 3, border_radius=8)
                
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=button["rect"].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)
    
    def choose_difficulty(self):
        """选择难度"""
        choosing = True
        while choosing:
            # 背景
            self.screen.fill(DARK_GRAY)
            
            title = self.fonts['large'].render("选择难度", True, WHITE)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 5))
            self.screen.blit(title, title_rect)
            
            # 难度按钮
            button_width = 350
            button_height = 80
            button_spacing = 30
            start_y = SCREEN_HEIGHT // 3
            
            difficulty_buttons = [
                {"text": "和平模式", "action": "peaceful", 
                 "description": "没有怪物，资源丰富，适合新手",
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y, button_width, button_height)},
                {"text": "普通模式", "action": "normal", 
                 "description": "标准生存体验，平衡的难度",
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + button_height + button_spacing, button_width, button_height)},
                {"text": "噩梦模式", "action": "nightmare", 
                 "description": "极限生存挑战，怪物更强资源更少",
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + 2 * (button_height + button_spacing), button_width, button_height)},
            ]
            
            # 返回按钮
            back_button = {"text": "返回", "action": "back", 
                          "rect": pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 100, 200, 50)}
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        choosing = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if back_button["rect"].collidepoint(event.pos):
                        choosing = False
                    for button in difficulty_buttons:
                        if button["rect"].collidepoint(event.pos):
                            self.difficulty = button["action"]
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse_pos = event.pos
            
            # 绘制难度按钮
            for button in difficulty_buttons:
                is_hover = button["rect"].collidepoint(self.mouse_pos)
                is_selected = button["action"] == self.difficulty
                
                if is_selected:
                    color = (0, 100, 0)
                    border_color = GREEN
                elif is_hover:
                    color = (80, 80, 80)
                    border_color = YELLOW
                else:
                    color = GRAY
                    border_color = WHITE
                
                pygame.draw.rect(self.screen, color, button["rect"], border_radius=10)
                pygame.draw.rect(self.screen, border_color, button["rect"], 3 if is_selected else 2, border_radius=10)
                
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=(button["rect"].centerx, button["rect"].centery - 15))
                self.screen.blit(text, text_rect)
                
                desc = self.fonts['small'].render(button["description"], True, LIGHT_GRAY)
                desc_rect = desc.get_rect(center=(button["rect"].centerx, button["rect"].centery + 15))
                self.screen.blit(desc, desc_rect)
            
            # 绘制返回按钮
            is_hover = back_button["rect"].collidepoint(self.mouse_pos)
            color = (100, 80, 80) if is_hover else (80, 60, 60)
            pygame.draw.rect(self.screen, color, back_button["rect"], border_radius=8)
            pygame.draw.rect(self.screen, WHITE, back_button["rect"], 2, border_radius=8)
            
            text = self.fonts['medium'].render(back_button["text"], True, WHITE)
            text_rect = text.get_rect(center=back_button["rect"].center)
            self.screen.blit(text, text_rect)
            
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
        
        # 初始化相机位置
        if self.player and self.camera:
            self.camera.update_immediate(
                self.player.x - SCREEN_WIDTH // 2,
                self.player.y - SCREEN_HEIGHT // 2
            )
        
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
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            elif event.type == pygame.KEYDOWN:
                # 检查是否有界面打开
                has_open_ui = False
                if self.player:
                    has_open_ui = (self.player.show_inventory or 
                                  self.player.show_crafting or 
                                  self.player.show_building)
                
                # 全局快捷键
                if event.key == pygame.K_ESCAPE:
                    if has_open_ui:
                        # 如果有界面打开，关闭所有界面
                        if self.player:
                            self.player.show_inventory = False
                            self.player.show_crafting = False
                            self.player.show_building = False
                    else:
                        # 没有界面打开，暂停游戏
                        self.game_state = 'paused'
                elif event.key == pygame.K_F11:
                    # 切换全屏
                    self.toggle_fullscreen()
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
                elif event.key == pygame.K_e:
                    # E键交互（采集、拾取等）
                    if self.player and not has_open_ui:
                        self.player.use_equipped_item()
                elif event.key == pygame.K_q:
                    # Q键丢弃物品
                    if self.player and not has_open_ui:
                        self.player.drop_item(self.player.selected_hotbar_slot, is_hotbar=True)
            
            # 鼠标点击事件处理
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.player:
                    # 检查是否有界面打开
                    has_open_ui = (self.player.show_inventory or 
                                  self.player.show_crafting or 
                                  self.player.show_building)
                    
                    if self.player.show_crafting:
                        # 合成界面点击
                        self.handle_crafting_click(event.pos)
                    elif self.player.show_building:
                        # 建造界面点击
                        self.handle_building_click(event.pos)
                    elif self.player.show_inventory:
                        # 背包界面点击
                        self.handle_inventory_click(event.pos)
                    else:
                        # 没有界面打开时，正常游戏操作
                        if event.button == 1:  # 左键
                            self.player.use_equipped_item()
                        elif event.button == 3:  # 右键
                            self.player.use_hotbar_item()
            
            # 玩家输入处理
            if self.player:
                self.player.handle_event(event)
    
    def toggle_fullscreen(self):
        """切换全屏模式"""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode(
                (self.info.current_w, self.info.current_h),
                pygame.FULLSCREEN
            )
            global SCREEN_WIDTH, SCREEN_HEIGHT
            SCREEN_WIDTH = self.info.current_w
            SCREEN_HEIGHT = self.info.current_h
        else:
            self.screen = pygame.display.set_mode((1280, 720))
            SCREEN_WIDTH = 1280
            SCREEN_HEIGHT = 720
    
    # 合成界面点击处理
    def handle_crafting_click(self, pos):
        """处理合成界面的点击事件"""
        if not self.player:
            return
        
        craft_width = 550
        craft_height = 500
        craft_x = (SCREEN_WIDTH - craft_width) // 2
        craft_y = (SCREEN_HEIGHT - craft_height) // 2
        
        # 检查是否点击了配方区域
        y_offset = 80
        for item_name, recipe in CRAFTING_RECIPES.items():
            if y_offset > craft_height - 40:
                break
            
            recipe_rect = pygame.Rect(craft_x + 20, craft_y + y_offset, craft_width - 40, 35)
            
            if recipe_rect.collidepoint(pos):
                # 检查是否可以合成
                can_craft = True
                for material, count in recipe.items():
                    if not self.player.has_item(material, count):
                        can_craft = False
                        break
                
                if can_craft:
                    # 执行合成
                    if self.player.craft_item(item_name):
                        # 添加成功消息
                        self.events.append({
                            'type': 'craft',
                            'message': f"合成成功: {item_name}",
                            'duration': 60
                        })
                else:
                    # 材料不足
                    self.events.append({
                        'type': 'craft',
                        'message': f"材料不足: {item_name}",
                        'duration': 60
                    })
                return
            
            y_offset += 45
    
    # 建造界面点击处理
    def handle_building_click(self, pos):
        """处理建造界面的点击事件"""
        if not self.player:
            return
        
        build_width = 550
        build_height = 500
        build_x = (SCREEN_WIDTH - build_width) // 2
        build_y = (SCREEN_HEIGHT - build_height) // 2
        
        # 检查是否点击了建筑区域
        y_offset = 80
        for building_name, info in BUILDING_TYPES.items():
            if y_offset > build_height - 40:
                break
            
            build_rect = pygame.Rect(build_x + 20, build_y + y_offset, build_width - 40, 35)
            
            if build_rect.collidepoint(pos):
                # 检查是否可以建造
                can_build = True
                for material, count in info['cost'].items():
                    if not self.player.has_item(material, count):
                        can_build = False
                        break
                
                if can_build:
                    # 尝试放置建筑
                    if self.player.place_building(building_name):
                        self.events.append({
                            'type': 'build',
                            'message': f"建造成功: {building_name}",
                            'duration': 60
                        })
                    else:
                        self.events.append({
                            'type': 'build',
                            'message': f"无法放置: {building_name}（位置被占用）",
                            'duration': 60
                        })
                else:
                    self.events.append({
                        'type': 'build',
                        'message': f"材料不足: {building_name}",
                        'duration': 60
                    })
                return
            
            y_offset += 45
    
    # 背包界面点击处理
    def handle_inventory_click(self, pos):
        """处理背包界面的点击事件"""
        if not self.player:
            return
        
        inv_width = 500
        inv_height = 450
        inv_x = (SCREEN_WIDTH - inv_width) // 2
        inv_y = (SCREEN_HEIGHT - inv_height) // 2
        
        slot_size = 60
        slot_spacing = 5
        start_x = inv_x + 40
        start_y = inv_y + 80
        
        # 检查点击了哪个物品格子
        for i in range(INVENTORY_SIZE):
            row = i // INVENTORY_COLS
            col = i % INVENTORY_COLS
            x = start_x + col * (slot_size + slot_spacing)
            y = start_y + row * (slot_size + slot_spacing)
            
            slot_rect = pygame.Rect(x, y, slot_size, slot_size)
            
            if slot_rect.collidepoint(pos):
                # 点击了格子
                if i < len(self.player.inventory):
                    item = self.player.inventory[i]
                    if item:
                        # 有物品，尝试移到快捷栏
                        # 这里简单处理：点击物品移到第一个空的快捷栏或背包末尾
                        self.events.append({
                            'type': 'inventory',
                            'message': f"点击物品: {item['name']}",
                            'duration': 30
                        })
                return
    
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
            if monster.state == 'dead':
                self.monsters.remove(monster)
        
        # 更新建筑
        for building in self.buildings[:]:
            building.update()
        
        # 更新物品
        for item in self.items[:]:
            item.update()
        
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
            if random.random() < WEATHER_TRANSITION_CHANCE:
                new_weather = random.choice(WEATHER_TYPES)
                if new_weather != self.current_weather:
                    self.current_weather = new_weather
                    self.weather_transition_timer = 0
    
    def trigger_horde(self):
        """触发尸潮"""
        from monster import Monster
        
        # 生成大量怪物
        horde_size = 10 + self.day * 2
        
        for _ in range(horde_size):
            # 在玩家周围随机位置生成
            angle = random.random() * math.pi * 2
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
        
        # 渲染昼夜效果
        self.render_day_night_effect()
        
        # 渲染天气效果
        self.render_weather_effect()
        
        # 渲染UI
        self.render_ui()
        
        # 渲染事件通知
        self.render_events()
        
        # 渲染小地图
        self.render_minimap()
        
        # 更新显示
        pygame.display.flip()
    
    def render_day_night_effect(self):
        """渲染昼夜效果"""
        time_percent = self.day_time / DAY_LENGTH
        is_night = time_percent > NIGHT_START
        
        if is_night:
            # 夜晚遮罩
            night_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            night_overlay.fill((0, 0, 50, 128))  # 深蓝色半透明
            self.screen.blit(night_overlay, (0, 0))
    
    def render_weather_effect(self):
        """渲染天气效果"""
        if self.current_weather in ['light_rain', 'heavy_rain']:
            # 下雨效果
            rain_intensity = 0.5 if self.current_weather == 'light_rain' else 1.0
            
            # 雨线
            for _ in range(int(50 * rain_intensity)):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                length = random.randint(10, 30)
                pygame.draw.line(self.screen, (150, 150, 200), 
                                (x, y), (x + random.randint(-5, 5), y + length), 1)
        
        elif self.current_weather == 'foggy':
            # 大雾效果
            fog_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fog_overlay.fill((200, 200, 200, 100))
            self.screen.blit(fog_overlay, (0, 0))
    
    def render_minimap(self):
        """渲染小地图"""
        if not self.player:
            return
        
        # 小地图尺寸
        minimap_size = 150
        minimap_x = SCREEN_WIDTH - minimap_size - 20
        minimap_y = 20
        
        # 背景
        pygame.draw.rect(self.screen, DARK_GRAY, (minimap_x, minimap_y, minimap_size, minimap_size))
        pygame.draw.rect(self.screen, WHITE, (minimap_x, minimap_y, minimap_size, minimap_size), 2)
        
        # 玩家位置（小地图中心）
        player_map_x = int(self.player.x / MAP_WIDTH * minimap_size)
        player_map_y = int(self.player.y / MAP_HEIGHT * minimap_size)
        
        # 绘制玩家
        pygame.draw.circle(self.screen, BLUE, 
                         (minimap_x + player_map_x, minimap_y + player_map_y), 4)
        
        # 绘制附近怪物
        for monster in self.monsters:
            dist = math.sqrt((monster.x - self.player.x)**2 + (monster.y - self.player.y)**2)
            if dist < 500:  # 只显示500像素内的怪物
                monster_map_x = int(monster.x / MAP_WIDTH * minimap_size)
                monster_map_y = int(monster.y / MAP_HEIGHT * minimap_size)
                pygame.draw.circle(self.screen, RED, 
                                 (minimap_x + monster_map_x, minimap_y + monster_map_y), 2)
    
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
        
        # 绘制属性条（左侧）
        bar_width = 200
        bar_height = 22
        bar_spacing = 5
        start_y = 20
        
        for i, attr in enumerate(attributes):
            x = 20
            y = start_y + i * (bar_height + bar_spacing)
            
            # 背景
            pygame.draw.rect(self.screen, (30, 30, 30), (x, y, bar_width, bar_height))
            pygame.draw.rect(self.screen, (80, 80, 80), (x, y, bar_width, bar_height), 1)
            
            # 填充
            fill_width = int((attr['value'] / attr['max']) * (bar_width - 4))
            if fill_width > 0:
                pygame.draw.rect(self.screen, attr['color'], (x + 2, y + 2, fill_width, bar_height - 4))
            
            # 文本
            text = f"{attr['name']}: {int(attr['value'])}/{int(attr['max'])}"
            text_surface = self.fonts['small'].render(text, True, WHITE)
            self.screen.blit(text_surface, (x + 5, y + 3))
        
        # 天数和时间（右上角，小地图下方）
        day_text = f"第 {self.day} 天"
        time_percent = self.day_time / DAY_LENGTH
        is_night = time_percent > NIGHT_START
        
        # 时间进度条
        time_bar_x = SCREEN_WIDTH - 180
        time_bar_y = 180
        
        # 背景
        pygame.draw.rect(self.screen, DARK_GRAY, (time_bar_x, time_bar_y, 160, 20))
        pygame.draw.rect(self.screen, WHITE, (time_bar_x, time_bar_y, 160, 20), 1)
        
        # 时间进度
        progress_width = int(time_percent * 156)
        progress_color = (255, 200, 100) if not is_night else (100, 100, 200)
        pygame.draw.rect(self.screen, progress_color, (time_bar_x + 2, time_bar_y + 2, progress_width, 16))
        
        # 天数文本
        day_surface = self.fonts['medium'].render(day_text, True, WHITE)
        self.screen.blit(day_surface, (time_bar_x, time_bar_y - 35))
        
        # 时间文本
        time_text = "夜晚" if is_night else "白天"
        time_color = LIGHT_BLUE if is_night else YELLOW
        time_surface = self.fonts['small'].render(time_text, True, time_color)
        self.screen.blit(time_surface, (time_bar_x + 120, time_bar_y - 30))
        
        # 天气
        weather_texts = {
            'sunny': '晴天',
            'cloudy': '阴天',
            'light_rain': '小雨',
            'heavy_rain': '暴雨',
            'foggy': '大雾'
        }
        weather_surface = self.fonts['small'].render(f"天气: {weather_texts.get(self.current_weather, '未知')}", True, WHITE)
        self.screen.blit(weather_surface, (time_bar_x, time_bar_y + 25))
        
        # 快捷栏（底部中央）
        hotbar_slot_count = 6
        slot_size = 60
        hotbar_total_width = hotbar_slot_count * slot_size
        hotbar_start_x = (SCREEN_WIDTH - hotbar_total_width) // 2
        hotbar_y = SCREEN_HEIGHT - slot_size - 20
        
        for i in range(hotbar_slot_count):
            x = hotbar_start_x + i * slot_size
            
            # 背景
            pygame.draw.rect(self.screen, (40, 40, 40), (x, hotbar_y, slot_size, slot_size))
            
            # 边框 - 选中的有特殊边框
            if i == self.player.selected_hotbar_slot:
                pygame.draw.rect(self.screen, YELLOW, (x, hotbar_y, slot_size, slot_size), 3)
            else:
                pygame.draw.rect(self.screen, (100, 100, 100), (x, hotbar_y, slot_size, slot_size), 2)
            
            # 显示物品
            if i < len(self.player.hotbar) and self.player.hotbar[i]:
                item = self.player.hotbar[i]
                
                # 物品背景色
                item_colors = {
                    'berry': RED,
                    'clean_water': LIGHT_BLUE,
                    'wood': BROWN,
                    'stone': GRAY,
                    'vine': GREEN
                }
                item_color = item_colors.get(item['name'], (150, 150, 150))
                
                # 绘制物品图标
                pygame.draw.rect(self.screen, item_color, (x + 10, hotbar_y + 10, slot_size - 20, slot_size - 20))
                pygame.draw.rect(self.screen, WHITE, (x + 10, hotbar_y + 10, slot_size - 20, slot_size - 20), 1)
                
                # 物品名称（首字）
                item_name = item['name'][:1] if len(item['name']) > 0 else '?'
                name_surface = self.fonts['small'].render(item_name, True, WHITE)
                name_rect = name_surface.get_rect(center=(x + slot_size // 2, hotbar_y + slot_size // 2))
                self.screen.blit(name_surface, name_rect)
                
                # 数量
                if item.get('count', 1) > 1:
                    count_text = str(item['count'])
                    count_surface = self.fonts['small'].render(count_text, True, WHITE)
                    self.screen.blit(count_surface, (x + slot_size - 25, hotbar_y + slot_size - 25))
            
            # 槽位序号
            slot_num = self.fonts['small'].render(str(i + 1), True, (150, 150, 150))
            self.screen.blit(slot_num, (x + 5, hotbar_y + 2))
        
        # 操作提示
        hint_text = "TAB:背包 | C:合成 | B:建造 | E:交互 | Q:丢弃 | F11:全屏"
        hint_surface = self.fonts['small'].render(hint_text, True, LIGHT_GRAY)
        self.screen.blit(hint_surface, (20, SCREEN_HEIGHT - 30))
        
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
        inv_width = 500
        inv_height = 450
        inv_x = (SCREEN_WIDTH - inv_width) // 2
        inv_y = (SCREEN_HEIGHT - inv_height) // 2
        
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        # 背包面板
        pygame.draw.rect(self.screen, (50, 50, 60), (inv_x, inv_y, inv_width, inv_height), border_radius=10)
        pygame.draw.rect(self.screen, (150, 150, 150), (inv_x, inv_y, inv_width, inv_height), 2, border_radius=10)
        
        # 标题
        title = self.fonts['large'].render("背包", True, WHITE)
        self.screen.blit(title, (inv_x + 20, inv_y + 15))
        
        # 物品格子
        slot_size = 60
        slot_spacing = 5
        start_x = inv_x + 40
        start_y = inv_y + 80
        
        for i in range(INVENTORY_SIZE):
            row = i // INVENTORY_COLS
            col = i % INVENTORY_COLS
            x = start_x + col * (slot_size + slot_spacing)
            y = start_y + row * (slot_size + slot_spacing)
            
            pygame.draw.rect(self.screen, (70, 70, 80), (x, y, slot_size, slot_size))
            pygame.draw.rect(self.screen, (100, 100, 100), (x, y, slot_size, slot_size), 1)
            
            # 显示物品
            if i < len(self.player.inventory) and self.player.inventory[i]:
                item = self.player.inventory[i]
                
                item_colors = {
                    'berry': RED,
                    'clean_water': LIGHT_BLUE,
                    'dirty_water': (100, 100, 200),
                    'wood': BROWN,
                    'stone': GRAY,
                    'iron': (150, 150, 150),
                    'vine': GREEN,
                    'herb': (100, 200, 100)
                }
                item_color = item_colors.get(item['name'], (150, 150, 150))
                
                pygame.draw.rect(self.screen, item_color, (x + 10, y + 10, slot_size - 20, slot_size - 20))
                
                # 物品名称
                name_surface = self.fonts['small'].render(item['name'][:2], True, WHITE)
                name_rect = name_surface.get_rect(center=(x + slot_size // 2, y + slot_size // 2))
                self.screen.blit(name_surface, name_rect)
                
                # 数量
                if item.get('count', 1) > 1:
                    count_text = str(item['count'])
                    count_surface = self.fonts['small'].render(count_text, True, WHITE)
                    self.screen.blit(count_surface, (x + slot_size - 25, y + slot_size - 25))
    
    def render_crafting(self):
        """渲染合成界面"""
        craft_width = 550
        craft_height = 500
        craft_x = (SCREEN_WIDTH - craft_width) // 2
        craft_y = (SCREEN_HEIGHT - craft_height) // 2
        
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.screen, (50, 50, 60), (craft_x, craft_y, craft_width, craft_height), border_radius=10)
        pygame.draw.rect(self.screen, (150, 150, 150), (craft_x, craft_y, craft_width, craft_height), 2, border_radius=10)
        
        title = self.fonts['large'].render("合成", True, WHITE)
        self.screen.blit(title, (craft_x + 20, craft_y + 15))
        
        # 显示配方列表
        y_offset = 80
        for i, (item_name, recipe) in enumerate(CRAFTING_RECIPES.items()):
            if y_offset > craft_height - 40:
                break
            
            # 检查是否可以合成
            can_craft = True
            for material, count in recipe.items():
                if not self.player.has_item(material, count):
                    can_craft = False
                    break
            
            color = GREEN if can_craft else GRAY
            
            # 配方背景
            recipe_rect = pygame.Rect(craft_x + 20, craft_y + y_offset, craft_width - 40, 35)
            pygame.draw.rect(self.screen, (60, 60, 70), recipe_rect)
            pygame.draw.rect(self.screen, color, recipe_rect, 2)
            
            # 配方文本
            recipe_text = f"{item_name}: {', '.join([f'{k} x{v}' for k, v in recipe.items()])}"
            text_surface = self.fonts['small'].render(recipe_text, True, color)
            self.screen.blit(text_surface, (craft_x + 30, craft_y + y_offset + 8))
            
            y_offset += 45
    
    def render_building(self):
        """渲染建造界面"""
        build_width = 550
        build_height = 500
        build_x = (SCREEN_WIDTH - build_width) // 2
        build_y = (SCREEN_HEIGHT - build_height) // 2
        
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.screen, (50, 50, 60), (build_x, build_y, build_width, build_height), border_radius=10)
        pygame.draw.rect(self.screen, (150, 150, 150), (build_x, build_y, build_width, build_height), 2, border_radius=10)
        
        title = self.fonts['large'].render("建造", True, WHITE)
        self.screen.blit(title, (build_x + 20, build_y + 15))
        
        # 显示建筑列表
        y_offset = 80
        for i, (building_name, info) in enumerate(BUILDING_TYPES.items()):
            if y_offset > build_height - 40:
                break
            
            # 检查是否可以建造
            can_build = True
            for material, count in info['cost'].items():
                if not self.player.has_item(material, count):
                    can_build = False
                    break
            
            color = GREEN if can_build else GRAY
            
            # 建筑背景
            build_rect = pygame.Rect(build_x + 20, build_y + y_offset, build_width - 40, 35)
            pygame.draw.rect(self.screen, (60, 60, 70), build_rect)
            pygame.draw.rect(self.screen, color, build_rect, 2)
            
            # 建筑文本
            build_text = f"{building_name}: {', '.join([f'{k} x{v}' for k, v in info['cost'].items()])} (HP:{info['health']})"
            text_surface = self.fonts['small'].render(build_text, True, color)
            self.screen.blit(text_surface, (build_x + 30, build_y + y_offset + 8))
            
            y_offset += 45
    
    def render_events(self):
        """渲染事件通知"""
        # 移除过期事件
        for event in self.events[:]:
            event['duration'] -= 1
            if event['duration'] <= 0:
                self.events.remove(event)
        
        # 渲染当前事件
        y_offset = SCREEN_HEIGHT // 4
        for event in self.events:
            # 闪烁效果
            if event['duration'] % 60 < 45:
                text_surface = self.fonts['medium'].render(event['message'], True, RED)
                text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
                
                # 背景
                bg_rect = text_rect.inflate(20, 10)
                pygame.draw.rect(self.screen, (50, 0, 0), bg_rect)
                pygame.draw.rect(self.screen, RED, bg_rect, 2)
                
                self.screen.blit(text_surface, text_rect)
            y_offset += 50
    
    def run_pause(self):
        """暂停菜单"""
        while self.game_state == 'paused':
            # 半透明背景
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.screen.blit(overlay, (0, 0))
            
            title = self.fonts['large'].render("游戏暂停", True, WHITE)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
            self.screen.blit(title, title_rect)
            
            # 按钮
            button_width = 250
            button_height = 60
            button_spacing = 20
            start_y = SCREEN_HEIGHT // 2 - button_height
            
            buttons = [
                {"text": "继续游戏", "action": "resume", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y, button_width, button_height)},
                {"text": "保存游戏", "action": "save", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + button_height + button_spacing, button_width, button_height)},
                {"text": "返回主菜单", "action": "menu", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + 2 * (button_height + button_spacing), button_width, button_height)},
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
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse_pos = event.pos
            
            # 绘制按钮
            for button in buttons:
                is_hover = button["rect"].collidepoint(self.mouse_pos)
                color = (100, 100, 100) if is_hover else GRAY
                
                pygame.draw.rect(self.screen, color, button["rect"], border_radius=8)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=8)
                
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
            
            title = self.fonts['title'].render("你死了", True, RED)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
            self.screen.blit(title, title_rect)
            
            stats_text = f"生存天数: {self.day} 天"
            stats_surface = self.fonts['large'].render(stats_text, True, WHITE)
            stats_rect = stats_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(stats_surface, stats_rect)
            
            # 按钮
            button_width = 250
            button_height = 60
            button_spacing = 30
            start_y = SCREEN_HEIGHT // 2 + 30
            
            buttons = [
                {"text": "重新开始", "action": "restart", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y, button_width, button_height)},
                {"text": "返回主菜单", "action": "menu", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + button_height + button_spacing, button_width, button_height)}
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
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse_pos = event.pos
            
            # 绘制按钮
            for button in buttons:
                is_hover = button["rect"].collidepoint(self.mouse_pos)
                color = (100, 100, 100) if is_hover else GRAY
                
                pygame.draw.rect(self.screen, color, button["rect"], border_radius=8)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=8)
                
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=button["rect"].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)
    
    def run_victory(self):
        """胜利界面"""
        while self.game_state == 'victory':
            self.screen.fill(BLACK)
            
            title = self.fonts['title'].render("恭喜！你存活下来了！", True, GREEN)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
            self.screen.blit(title, title_rect)
            
            stats_text = f"最终生存天数: {self.day} 天"
            stats_surface = self.fonts['large'].render(stats_text, True, WHITE)
            stats_rect = stats_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(stats_surface, stats_rect)
            
            # 按钮
            button_width = 250
            button_height = 60
            button_spacing = 30
            start_y = SCREEN_HEIGHT // 2 + 30
            
            buttons = [
                {"text": "再来一局", "action": "restart", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y, button_width, button_height)},
                {"text": "返回主菜单", "action": "menu", 
                 "rect": pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, start_y + button_height + button_spacing, button_width, button_height)}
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
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse_pos = event.pos
            
            # 绘制按钮
            for button in buttons:
                is_hover = button["rect"].collidepoint(self.mouse_pos)
                color = (100, 100, 100) if is_hover else GRAY
                
                pygame.draw.rect(self.screen, color, button["rect"], border_radius=8)
                pygame.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=8)
                
                text = self.fonts['medium'].render(button["text"], True, WHITE)
                text_rect = text.get_rect(center=button["rect"].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()
