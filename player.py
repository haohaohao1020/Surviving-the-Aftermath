import pygame
import math
from config import *

class Player:
    def __init__(self, x, y, game):
        self.x = x
        self.y = y
        self.width = 24
        self.height = 24
        self.game = game
        
        # 生存属性
        self.health = PLAYER_MAX_HEALTH
        self.hunger = PLAYER_MAX_HUNGER
        self.thirst = PLAYER_MAX_THIRST
        self.stamina = PLAYER_MAX_STAMINA
        self.temperature = PLAYER_MAX_TEMPERATURE
        self.infection = 0
        
        # 状态效果
        self.bleeding = False
        self.cold = False
        self.infected = False
        self.exhausted = False
        self.sick = False
        
        # 移动和朝向
        self.dx = 0
        self.dy = 0
        self.facing_angle = 0
        
        # 背包和快捷栏
        self.inventory = [None] * INVENTORY_SIZE
        self.hotbar = [None] * 6
        self.selected_hotbar_slot = 0
        
        # 装备
        self.equipped_weapon = None
        self.equipped_tool = None
        
        # 状态标志
        self.show_inventory = False
        self.show_crafting = False
        self.show_building = False
        
        # 采集状态
        self.is_gathering = False
        self.gather_target = None
        self.gather_progress = 0
        self.gather_time = 0
        
        # 攻击状态
        self.is_attacking = False
        self.attack_cooldown = 0
        self.attack_range = 50
        self.attack_damage = 10
        
        # 建造状态
        self.build_preview = None
        self.selected_building = None
        
        # 给玩家初始物品
        self.give_starting_items()
    
    def give_starting_items(self):
        """给玩家初始物品"""
        # 添加到快捷栏（直接使用快捷栏，不重复添加到背包）
        self.hotbar[0] = {'name': 'berry', 'count': 10}
        self.hotbar[1] = {'name': 'clean_water', 'count': 5}
        
        # 其他物品添加到背包
        self.add_item('stone', 5)
        self.add_item('wood', 3)
        self.add_item('vine', 2)
    
    def handle_event(self, event):
        """处理输入事件 - 现在只处理特定事件，大部分事件由 main.py 处理"""
        # 这个方法保留是为了兼容性，但主要事件处理已移到 main.py
        # 避免重复处理事件
        pass
    
    def update(self):
        """更新玩家状态"""
        # 检查是否有界面打开（背包、合成、建造）
        has_open_ui = self.show_inventory or self.show_crafting or self.show_building
        
        if not has_open_ui:
            # 只有在没有界面打开时才处理移动和攻击
            # 获取按键输入
            keys = pygame.key.get_pressed()
            
            # 移动
            self.dx = 0
            self.dy = 0
            speed = PLAYER_SPEED
            
            # 冲刺（消耗体力）
            if keys[pygame.K_LSHIFT] and self.stamina > 0:
                speed *= 1.5
                self.stamina -= 0.2
            else:
                # 恢复体力
                if self.stamina < PLAYER_MAX_STAMINA:
                    self.stamina += STAMINA_REGEN
            
            # WASD移动
            if keys[pygame.K_w]:
                self.dy = -speed
            if keys[pygame.K_s]:
                self.dy = speed
            if keys[pygame.K_a]:
                self.dx = -speed
            if keys[pygame.K_d]:
                self.dx = speed
            
            # 归一化对角移动
            if self.dx != 0 and self.dy != 0:
                self.dx *= 0.707
                self.dy *= 0.707
            
            # 计算朝向（鼠标方向）
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if self.game.camera:
                screen_x = self.x - self.game.camera.x
                screen_y = self.y - self.game.camera.y
                self.facing_angle = math.atan2(mouse_y - screen_y, mouse_x - screen_x)
            
            # 移动和碰撞检测
            if self.dx != 0:
                new_x = self.x + self.dx
                if not self.check_collision(new_x, self.y):
                    self.x = new_x
            
            if self.dy != 0:
                new_y = self.y + self.dy
                if not self.check_collision(self.x, new_y):
                    self.y = new_y
            
            # 限制在地图范围内
            self.x = max(self.width // 2, min(MAP_WIDTH - self.width // 2, self.x))
            self.y = max(self.height // 2, min(MAP_HEIGHT - self.height // 2, self.y))
        
        # 更新属性（无论界面是否打开都更新）
        self.update_attributes()
        
        # 更新状态效果
        self.update_status_effects()
        
        # 更新冷却
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # 更新采集进度
        if self.is_gathering and not has_open_ui:
            self.gather_progress += 1
            if self.gather_progress >= self.gather_time:
                self.finish_gathering()
    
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
        
        return False
    
    def rect_collision(self, x1, y1, w1, h1, x2, y2, w2, h2):
        """矩形碰撞检测"""
        return (x1 - w1//2 < x2 + w2//2 and
                x1 + w1//2 > x2 - w2//2 and
                y1 - h1//2 < y2 + h2//2 and
                y1 + h1//2 > y2 - h2//2)
    
    def update_attributes(self):
        """更新生存属性"""
        settings = DIFFICULTY_SETTINGS.get(self.game.difficulty, DIFFICULTY_SETTINGS['normal'])
        decay_multiplier = settings['stat_decay_multiplier']
        
        # 饥饿下降
        if self.hunger > 0:
            self.hunger -= HUNGER_DECAY * decay_multiplier
        else:
            # 饥饿导致生命值下降
            self.health -= 0.05
        
        # 口渴下降
        if self.thirst > 0:
            self.thirst -= THIRST_DECAY * decay_multiplier
        else:
            # 口渴导致生命值下降
            self.health -= 0.1
        
        # 体温变化
        target_temp = 70  # 正常体温
        weather_effect = 0
        
        if self.game.current_weather == 'light_rain':
            weather_effect = -10
        elif self.game.current_weather == 'heavy_rain':
            weather_effect = -20
        elif self.game.current_weather == 'foggy':
            weather_effect = -5
        
        # 夜晚更冷
        time_percent = self.game.day_time / DAY_LENGTH
        if time_percent > NIGHT_START:
            weather_effect -= 10
        
        # 靠近篝火会变暖
        near_campfire = False
        for building in self.game.buildings:
            if building.building_type == 'campfire':
                dist = math.sqrt((self.x - building.x)**2 + (self.y - building.y)**2)
                if dist < 100:
                    near_campfire = True
                    weather_effect += 20
                    break
        
        # 体温调整
        if self.temperature < target_temp + weather_effect:
            self.temperature += TEMPERATURE_DECAY * 2
        elif self.temperature > target_temp + weather_effect:
            self.temperature -= TEMPERATURE_DECAY * 2
        
        # 体温过低或过高的影响
        if self.temperature < 30:
            self.cold = True
            self.health -= 0.03
        elif self.temperature > 90:
            self.health -= 0.02
        else:
            self.cold = False
        
        # 感染值变化
        if self.infection > 0:
            self.infection -= INFECTION_DECAY
            self.infected = True
            
            # 感染导致生命值下降
            if self.infection > 50:
                self.health -= 0.05
            elif self.infection > 20:
                self.health -= 0.02
        else:
            self.infected = False
    
    def update_status_effects(self):
        """更新状态效果"""
        # 流血
        if self.bleeding:
            self.health -= 0.1
        
        # 生病（食用生肉等）
        if self.sick:
            self.health -= 0.03
            self.hunger -= 0.02
            self.thirst -= 0.02
        
        # 体力耗尽
        if self.stamina <= 0:
            self.exhausted = True
        elif self.stamina >= 30:
            self.exhausted = False
    
    def use_equipped_item(self):
        """使用装备的物品（攻击/采集）- 左键点击"""
        if self.attack_cooldown > 0:
            return
        
        # 首先检查是否有怪物在攻击范围内 - 优先攻击
        has_monster_in_range = False
        
        # 获取攻击范围
        current_item = self.hotbar[self.selected_hotbar_slot]
        if current_item:
            item_info = ITEM_TYPES.get(current_item['name'], {})
            attack_range = item_info.get('range', 50)
        else:
            attack_range = 40
        
        # 检查是否有怪物在攻击范围内
        for monster in self.game.monsters:
            dx = monster.x - self.x
            dy = monster.y - self.y
            distance = math.sqrt(dx**2 + dy**2)
            
            # 检查朝向
            monster_angle = math.atan2(dy, dx)
            angle_diff = abs(monster_angle - self.facing_angle)
            if angle_diff > math.pi:
                angle_diff = 2 * math.pi - angle_diff
            
            if distance < attack_range and angle_diff < 1.0:  # 约57度
                has_monster_in_range = True
                break
        
        # 如果有怪物，直接攻击
        if has_monster_in_range:
            self.attack()
            return
        
        # 如果没有怪物，检查是否是工具，尝试采集
        if current_item:
            item_name = current_item['name']
            item_type = ITEM_TYPES.get(item_name, {}).get('type', '')
            
            if item_type == 'tool':
                self.gather(item_name)
            elif item_type == 'weapon':
                # 没有怪物时，用武器也可以尝试采集（如砍伐）
                self.gather(item_name)
            else:
                # 其他物品，尝试徒手采集
                self.gather('fist')
        else:
            # 徒手尝试采集
            self.gather('fist')
    
    def use_hotbar_item(self):
        """使用快捷栏物品（右键）"""
        current_item = self.hotbar[self.selected_hotbar_slot]
        if not current_item:
            return
        
        item_name = current_item['name']
        item_info = ITEM_TYPES.get(item_name, {})
        item_type = item_info.get('type', '')
        
        if item_type == 'food':
            self.eat_food(item_name)
        elif item_type == 'drink':
            self.drink(item_name)
        elif item_type == 'medicine':
            self.use_medicine(item_name)
    
    def eat_food(self, food_name):
        """食用食物"""
        food_info = ITEM_TYPES.get(food_name, {})
        if not food_info:
            return
        
        # 增加饥饿值
        hunger_restore = food_info.get('hunger', 0)
        health_change = food_info.get('health', 0)
        
        self.hunger = min(PLAYER_MAX_HUNGER, self.hunger + hunger_restore)
        self.health = max(0, min(PLAYER_MAX_HEALTH, self.health + health_change))
        
        # 生肉可能导致生病
        if food_name == 'raw_meat':
            import random
            if random.random() < 0.3:
                self.sick = True
                self.game.events.append({
                    'type': 'status',
                    'message': "你感到不舒服...",
                    'duration': 120
                })
        
        # 移除物品
        self.remove_item_from_hotbar(self.selected_hotbar_slot, 1)
    
    def drink(self, drink_name):
        """饮用饮品"""
        drink_info = ITEM_TYPES.get(drink_name, {})
        if not drink_info:
            return
        
        thirst_restore = drink_info.get('thirst', 0)
        health_change = drink_info.get('health', 0)
        
        self.thirst = min(PLAYER_MAX_THIRST, self.thirst + thirst_restore)
        self.health = max(0, min(PLAYER_MAX_HEALTH, self.health + health_change))
        
        # 脏水可能导致感染
        if drink_name == 'dirty_water':
            import random
            if random.random() < 0.4:
                self.infection = min(PLAYER_MAX_INFECTION, self.infection + 20)
                self.game.events.append({
                    'type': 'status',
                    'message': "你感到有些不适...",
                    'duration': 120
                })
        
        # 移除物品
        self.remove_item_from_hotbar(self.selected_hotbar_slot, 1)
    
    def use_medicine(self, medicine_name):
        """使用药品"""
        medicine_info = ITEM_TYPES.get(medicine_name, {})
        if not medicine_info:
            return
        
        health_restore = medicine_info.get('health', 0)
        infection_reduce = medicine_info.get('infection', 0)
        
        self.health = min(PLAYER_MAX_HEALTH, self.health + health_restore)
        self.infection = max(0, self.infection + infection_reduce)
        
        # 移除物品
        self.remove_item_from_hotbar(self.selected_hotbar_slot, 1)
    
    def attack(self):
        """攻击"""
        current_item = self.hotbar[self.selected_hotbar_slot]
        if current_item:
            item_info = ITEM_TYPES.get(current_item['name'], {})
            self.attack_damage = item_info.get('damage', 10)
            self.attack_range = item_info.get('range', 50)
        else:
            self.attack_damage = 5
            self.attack_range = 40
        
        self.is_attacking = True
        self.attack_cooldown = 30
        
        # 检查是否击中怪物
        for monster in self.game.monsters[:]:
            dx = monster.x - self.x
            dy = monster.y - self.y
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance < self.attack_range:
                # 检查朝向
                monster_angle = math.atan2(dy, dx)
                angle_diff = abs(monster_angle - self.facing_angle)
                if angle_diff > math.pi:
                    angle_diff = 2 * math.pi - angle_diff
                
                if angle_diff < 0.8:  # 约45度
                    # 击中！
                    monster.take_damage(self.attack_damage)
                    
                    # 击退效果
                    knockback = 10
                    monster.x += math.cos(self.facing_angle) * knockback
                    monster.y += math.sin(self.facing_angle) * knockback
                    
                    # 减少工具/武器耐久
                    if current_item and 'durability' in current_item:
                        current_item['durability'] -= 1
                        if current_item['durability'] <= 0:
                            self.remove_item_from_hotbar(self.selected_hotbar_slot, 1)
    
    def gather(self, tool_name):
        """采集资源"""
        if self.is_gathering:
            return
        
        # 寻找可采集的目标
        gather_target = None
        gather_type = None
        
        # 检查附近的资源
        for item in self.game.items[:]:
            if item.is_collectible:
                dx = item.x - self.x
                dy = item.y - self.y
                distance = math.sqrt(dx**2 + dy**2)
                
                if distance < 80:
                    gather_target = item
                    gather_type = item.item_type
                    break
        
        # 如果没有找到可拾取的物品，检查地图上的资源
        if not gather_target and self.game.map:
            tile_x = int(self.x // TILE_SIZE)
            tile_y = int(self.y // TILE_SIZE)
            
            # 检查周围的格子
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    tx = tile_x + dx
                    ty = tile_y + dy
                    
                    if self.game.map.has_resource(tx, ty):
                        gather_type = self.game.map.get_resource_type(tx, ty)
                        gather_target = (tx, ty)
                        break
                if gather_target:
                    break
        
        if gather_target and gather_type:
            self.is_gathering = True
            self.gather_target = gather_target
            self.gather_type = gather_type
            self.gather_progress = 0
            self.gather_time = GATHER_TIME.get(gather_type, 60)
            
            # 工具加速采集
            if tool_name != 'fist':
                tool_info = ITEM_TYPES.get(tool_name, {})
                if 'axe' in tool_name and gather_type in ['tree', 'vine']:
                    self.gather_time = int(self.gather_time * 0.5)
                elif 'pickaxe' in tool_name and gather_type in ['rock', 'stone']:
                    self.gather_time = int(self.gather_time * 0.5)
    
    def finish_gathering(self):
        """完成采集"""
        if self.gather_type == 'tree':
            self.add_item('wood', 3)
            # 有几率获得额外资源
            import random
            if random.random() < 0.3:
                self.add_item('vine', 1)
        elif self.gather_type == 'rock':
            self.add_item('stone', 3)
            import random
            if random.random() < 0.2:
                self.add_item('iron', 1)
        elif self.gather_type == 'stone':
            self.add_item('stone', 1)
        elif self.gather_type == 'vine':
            self.add_item('vine', 1)
        elif self.gather_type == 'berry':
            self.add_item('berry', 2)
        
        # 如果是地图上的资源，移除它
        if isinstance(self.gather_target, tuple):
            tx, ty = self.gather_target
            if self.game.map:
                self.game.map.remove_resource(tx, ty)
        else:
            # 如果是地面物品，移除它
            if self.gather_target in self.game.items:
                self.game.items.remove(self.gather_target)
        
        self.is_gathering = False
        self.gather_target = None
    
    def add_item(self, item_name, count=1):
        """添加物品到背包"""
        # 先尝试堆叠到已有物品
        for i, item in enumerate(self.inventory):
            if item and item['name'] == item_name:
                max_stack = MAX_STACK_SIZE
                current_count = item.get('count', 1)
                space_available = max_stack - current_count
                
                if space_available > 0:
                    add_count = min(count, space_available)
                    item['count'] = current_count + add_count
                    count -= add_count
                    
                    if count <= 0:
                        return True
        
        # 尝试添加到空格子
        for i, item in enumerate(self.inventory):
            if item is None:
                item_data = {'name': item_name, 'count': count}
                
                # 添加耐久度如果是工具/武器
                item_info = ITEM_TYPES.get(item_name, {})
                if 'durability' in item_info:
                    item_data['durability'] = item_info['durability']
                
                self.inventory[i] = item_data
                return True
        
        # 背包已满
        return False
    
    def remove_item(self, item_name, count=1):
        """从背包移除物品"""
        remaining = count
        
        for i, item in enumerate(self.inventory):
            if item and item['name'] == item_name:
                item_count = item.get('count', 1)
                if item_count <= remaining:
                    remaining -= item_count
                    self.inventory[i] = None
                else:
                    item['count'] = item_count - remaining
                    remaining = 0
                
                if remaining <= 0:
                    return True
        
        return remaining == 0
    
    def remove_item_from_hotbar(self, slot, count=1):
        """从快捷栏移除物品"""
        if slot < 0 or slot >= len(self.hotbar):
            return False
        
        item = self.hotbar[slot]
        if not item:
            return False
        
        item_count = item.get('count', 1)
        if item_count <= count:
            self.hotbar[slot] = None
        else:
            item['count'] = item_count - count
        
        return True
    
    def has_item(self, item_name, count=1):
        """检查是否有足够的物品"""
        total = 0
        
        # 检查背包
        for item in self.inventory:
            if item and item['name'] == item_name:
                total += item.get('count', 1)
        
        # 检查快捷栏
        for item in self.hotbar:
            if item and item['name'] == item_name:
                total += item.get('count', 1)
        
        return total >= count
    
    def get_item_count(self, item_name):
        """获取物品数量"""
        total = 0
        
        for item in self.inventory:
            if item and item['name'] == item_name:
                total += item.get('count', 1)
        
        for item in self.hotbar:
            if item and item['name'] == item_name:
                total += item.get('count', 1)
        
        return total
    
    def toggle_inventory(self):
        """切换背包显示"""
        self.show_inventory = not self.show_inventory
        if self.show_inventory:
            self.show_crafting = False
            self.show_building = False
    
    def toggle_crafting(self):
        """切换合成显示"""
        self.show_crafting = not self.show_crafting
        if self.show_crafting:
            self.show_inventory = False
            self.show_building = False
    
    def toggle_building(self):
        """切换建造显示"""
        self.show_building = not self.show_building
        if self.show_building:
            self.show_inventory = False
            self.show_crafting = False
    
    def select_hotbar_slot(self, slot):
        """选择快捷栏槽位"""
        if 0 <= slot < len(self.hotbar):
            self.selected_hotbar_slot = slot
    
    def take_damage(self, damage):
        """受到伤害"""
        import random
        
        # 有几率闪避
        if random.random() < 0.1:  # 10%闪避几率
            return False
        
        self.health -= damage
        
        # 有几率流血
        if random.random() < 0.3:
            self.bleeding = True
        
        # 击退
        # 计算攻击者方向的反方向（简化处理）
        return True
    
    def render(self, screen, camera):
        """渲染玩家"""
        screen_x = int(self.x - camera.x)
        screen_y = int(self.y - camera.y)
        
        # 绘制玩家身体
        pygame.draw.circle(screen, BLUE, (screen_x, screen_y), self.width // 2)
        
        # 绘制朝向指示
        line_length = 20
        end_x = screen_x + math.cos(self.facing_angle) * line_length
        end_y = screen_y + math.sin(self.facing_angle) * line_length
        pygame.draw.line(screen, WHITE, (screen_x, screen_y), (end_x, end_y), 2)
        
        # 绘制采集进度
        if self.is_gathering:
            progress_width = 40
            progress_height = 6
            progress_x = screen_x - progress_width // 2
            progress_y = screen_y - 30
            
            # 背景
            pygame.draw.rect(screen, DARK_GRAY, (progress_x, progress_y, progress_width, progress_height))
            
            # 进度
            fill_width = int((self.gather_progress / self.gather_time) * progress_width)
            pygame.draw.rect(screen, GREEN, (progress_x, progress_y, fill_width, progress_height))
        
        # 绘制状态效果指示器
        status_y = screen_y + 25
        if self.bleeding:
            pygame.draw.circle(screen, RED, (screen_x - 20, status_y), 5)
        if self.cold:
            pygame.draw.circle(screen, LIGHT_BLUE, (screen_x - 10, status_y), 5)
        if self.infected:
            pygame.draw.circle(screen, PURPLE, (screen_x, status_y), 5)
        if self.sick:
            pygame.draw.circle(screen, GREEN, (screen_x + 10, status_y), 5)
        if self.exhausted:
            pygame.draw.circle(screen, YELLOW, (screen_x + 20, status_y), 5)
    
    # 合成系统
    def craft_item(self, item_name):
        """合成物品"""
        if item_name not in CRAFTING_RECIPES:
            return False
        
        recipe = CRAFTING_RECIPES[item_name]
        
        # 检查是否有足够的材料
        for material, count in recipe.items():
            if not self.has_item(material, count):
                return False
        
        # 移除材料
        for material, count in recipe.items():
            self.remove_item(material, count)
        
        # 添加合成的物品
        self.add_item(item_name, 1)
        
        return True
    
    # 建造系统
    def place_building(self, building_type):
        """放置建筑"""
        from building import Building
        
        if building_type not in BUILDING_TYPES:
            return False
        
        building_info = BUILDING_TYPES[building_type]
        
        # 检查是否有足够的材料
        for material, count in building_info['cost'].items():
            if not self.has_item(material, count):
                return False
        
        # 计算放置位置（玩家前方）
        place_distance = 50
        place_x = self.x + math.cos(self.facing_angle) * place_distance
        place_y = self.y + math.sin(self.facing_angle) * place_distance
        
        # 对齐到格子
        place_x = round(place_x / TILE_SIZE) * TILE_SIZE
        place_y = round(place_y / TILE_SIZE) * TILE_SIZE
        
        # 检查是否可以放置
        tile_x = int(place_x // TILE_SIZE)
        tile_y = int(place_y // TILE_SIZE)
        
        if self.game.map and self.game.map.is_solid(tile_x, tile_y):
            return False
        
        # 检查与其他建筑的碰撞
        for building in self.game.buildings:
            if abs(building.x - place_x) < TILE_SIZE and abs(building.y - place_y) < TILE_SIZE:
                return False
        
        # 移除材料
        for material, count in building_info['cost'].items():
            self.remove_item(material, count)
        
        # 创建建筑
        building = Building(place_x, place_y, building_type, self.game)
        self.game.buildings.append(building)
        
        return True
    
    # 烹饪系统
    def cook_item(self, raw_item_name):
        """烹饪物品"""
        # 检查是否有篝火
        has_campfire = False
        for building in self.game.buildings:
            if building.building_type == 'campfire' and building.is_lit:
                dist = math.sqrt((self.x - building.x)**2 + (self.y - building.y)**2)
                if dist < 100:
                    has_campfire = True
                    break
        
        if not has_campfire:
            return False
        
        # 烹饪配方
        cooking_recipes = {
            'raw_meat': 'cooked_meat',
            'dirty_water': 'clean_water',
            'berry': 'berry'  # 浆果不需要烹饪
        }
        
        if raw_item_name not in cooking_recipes:
            return False
        
        cooked_item_name = cooking_recipes[raw_item_name]
        
        # 检查是否有原材料
        if not self.has_item(raw_item_name, 1):
            return False
        
        # 移除原材料
        self.remove_item(raw_item_name, 1)
        
        # 添加烹饪后的物品
        self.add_item(cooked_item_name, 1)
        
        return True
    
    # 快捷栏和背包交互
    def move_item_to_hotbar(self, inventory_slot, hotbar_slot):
        """将物品从背包移到快捷栏"""
        if inventory_slot < 0 or inventory_slot >= len(self.inventory):
            return False
        if hotbar_slot < 0 or hotbar_slot >= len(self.hotbar):
            return False
        
        # 交换
        self.inventory[inventory_slot], self.hotbar[hotbar_slot] = \
            self.hotbar[hotbar_slot], self.inventory[inventory_slot]
        
        return True
    
    def drop_item(self, slot, is_hotbar=False):
        """丢弃物品"""
        from item import Item
        
        if is_hotbar:
            if slot < 0 or slot >= len(self.hotbar):
                return False
            item = self.hotbar[slot]
            if not item:
                return False
            
            # 创建地面物品
            drop_distance = 30
            drop_x = self.x + math.cos(self.facing_angle) * drop_distance
            drop_y = self.y + math.sin(self.facing_angle) * drop_distance
            
            ground_item = Item(drop_x, drop_y, item['name'], item.get('count', 1))
            self.game.items.append(ground_item)
            
            self.hotbar[slot] = None
        else:
            if slot < 0 or slot >= len(self.inventory):
                return False
            item = self.inventory[slot]
            if not item:
                return False
            
            drop_distance = 30
            drop_x = self.x + math.cos(self.facing_angle) * drop_distance
            drop_y = self.y + math.sin(self.facing_angle) * drop_distance
            
            ground_item = Item(drop_x, drop_y, item['name'], item.get('count', 1))
            self.game.items.append(ground_item)
            
            self.inventory[slot] = None
        
        return True
    
    # 使用篝火
    def use_campfire(self):
        """使用篝火（添加燃料）"""
        # 检查是否有附近的篝火
        for building in self.game.buildings:
            if building.building_type == 'campfire':
                dist = math.sqrt((self.x - building.x)**2 + (self.y - building.y)**2)
                if dist < 80:
                    # 尝试添加木材
                    if self.has_item('wood', 1):
                        self.remove_item('wood', 1)
                        building.add_fuel(30)
                        return True
                    # 或者添加其他可燃物
                    elif self.has_item('vine', 2):
                        self.remove_item('vine', 2)
                        building.add_fuel(15)
                        return True
        
        return False
    
    # 农田交互
    def interact_with_farmland(self):
        """与农田交互"""
        for building in self.game.buildings:
            if building.building_type == 'farmland':
                dist = math.sqrt((self.x - building.x)**2 + (self.y - building.y)**2)
                if dist < 60:
                    # 如果没有作物，尝试种植
                    if not building.crop:
                        if self.has_item('seed', 1):
                            self.remove_item('seed', 1)
                            building.plant_crop('seed')
                            return True
                    # 如果作物成熟，收获
                    elif building.growth_stage >= 3:
                        harvested = building.harvest()
                        for item_name, count in harvested:
                            self.add_item(item_name, count)
                        return True
                    # 浇水
                    elif not building.watered:
                        if self.has_item('clean_water', 1) or self.has_item('dirty_water', 1):
                            # 优先使用脏水
                            if self.has_item('dirty_water', 1):
                                self.remove_item('dirty_water', 1)
                            else:
                                self.remove_item('clean_water', 1)
                            building.water()
                            return True
        
        return False
