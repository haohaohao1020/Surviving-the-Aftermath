import os
import json
import shutil
from datetime import datetime

class SaveManager:
    def __init__(self, game):
        self.game = game
        self.save_dir = os.path.join(os.path.dirname(__file__), 'saves')
        
        # 确保保存目录存在
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
    
    def save_game(self, slot=1):
        """保存游戏"""
        save_data = {
            # 游戏状态
            'game_time': self.game.game_time,
            'day': self.game.day,
            'day_time': self.game.day_time,
            'difficulty': self.game.difficulty,
            'current_weather': self.game.current_weather,
            'horde_day': self.game.horde_day,
            
            # 玩家数据
            'player': self.save_player(),
            
            # 怪物数据
            'monsters': self.save_monsters(),
            
            # 建筑数据
            'buildings': self.save_buildings(),
            
            # 物品数据
            'items': self.save_items(),
            
            # 迷雾数据
            'fog': self.save_fog(),
            
            # 保存时间
            'save_time': datetime.now().isoformat()
        }
        
        # 保存到文件
        save_file = os.path.join(self.save_dir, f'slot_{slot}.json')
        
        try:
            with open(save_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存失败: {e}")
            return False
    
    def save_player(self):
        """保存玩家数据"""
        if not self.game.player:
            return None
        
        player = self.game.player
        
        return {
            'x': player.x,
            'y': player.y,
            'health': player.health,
            'hunger': player.hunger,
            'thirst': player.thirst,
            'stamina': player.stamina,
            'temperature': player.temperature,
            'infection': player.infection,
            'bleeding': player.bleeding,
            'cold': player.cold,
            'infected': player.infected,
            'exhausted': player.exhausted,
            'sick': player.sick,
            'inventory': self.save_inventory(player.inventory),
            'hotbar': self.save_inventory(player.hotbar),
            'selected_hotbar_slot': player.selected_hotbar_slot
        }
    
    def save_inventory(self, inventory):
        """保存背包数据"""
        saved = []
        for item in inventory:
            if item:
                saved.append(item.copy())
            else:
                saved.append(None)
        return saved
    
    def save_monsters(self):
        """保存怪物数据"""
        saved = []
        for monster in self.game.monsters:
            if monster.state != 'dead':
                saved.append({
                    'x': monster.x,
                    'y': monster.y,
                    'monster_type': monster.monster_type,
                    'health': monster.health
                })
        return saved
    
    def save_buildings(self):
        """保存建筑数据"""
        saved = []
        for building in self.game.buildings:
            building_data = {
                'x': building.x,
                'y': building.y,
                'building_type': building.building_type,
                'health': building.health
            }
            
            # 建筑特定数据
            if building.building_type == 'storage_box' and building.inventory:
                building_data['inventory'] = self.save_inventory(building.inventory)
            
            if building.building_type == 'farmland':
                building_data['crop'] = building.crop
                building_data['growth_stage'] = building.growth_stage
                building_data['growth_progress'] = building.growth_progress
                building_data['watered'] = building.watered
            
            if building.building_type == 'campfire':
                building_data['is_lit'] = building.is_lit
                building_data['fuel'] = building.fuel
            
            if building.building_type == 'trap':
                building_data['triggered'] = building.triggered
            
            saved.append(building_data)
        return saved
    
    def save_items(self):
        """保存地面物品数据"""
        saved = []
        for item in self.game.items:
            saved.append({
                'x': item.x,
                'y': item.y,
                'item_name': item.item_name,
                'count': item.count
            })
        return saved
    
    def save_fog(self):
        """保存迷雾数据"""
        if not self.game.fog:
            return None
        
        # 只保存已探索的格子坐标
        explored = []
        for x in range(self.game.fog.fog_width):
            for y in range(self.game.fog.fog_height):
                if self.game.fog.explored[x][y]:
                    explored.append((x, y))
        
        return {
            'fog_width': self.game.fog.fog_width,
            'fog_height': self.game.fog.fog_height,
            'explored': explored
        }
    
    def load_game(self, slot=1):
        """加载游戏"""
        save_file = os.path.join(self.save_dir, f'slot_{slot}.json')
        
        if not os.path.exists(save_file):
            print(f"存档不存在: {save_file}")
            return False
        
        try:
            with open(save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            # 导入需要的模块
            from player import Player
            from game_map import GameMap
            from fog import FogSystem
            from camera import Camera
            from monster import Monster
            from building import Building
            from item import Item
            
            # 加载游戏状态
            self.game.game_time = save_data.get('game_time', 0)
            self.game.day = save_data.get('day', 1)
            self.game.day_time = save_data.get('day_time', 0)
            self.game.difficulty = save_data.get('difficulty', 'normal')
            self.game.current_weather = save_data.get('current_weather', 'sunny')
            self.game.horde_day = save_data.get('horde_day', HORDE_INTERVAL)
            
            # 重新初始化地图
            self.game.map = GameMap(self.game)
            self.game.map.generate_terrain()
            
            # 加载玩家
            player_data = save_data.get('player')
            if player_data:
                self.game.player = Player(player_data['x'], player_data['y'], self.game)
                self.game.player.health = player_data.get('health', PLAYER_MAX_HEALTH)
                self.game.player.hunger = player_data.get('hunger', PLAYER_MAX_HUNGER)
                self.game.player.thirst = player_data.get('thirst', PLAYER_MAX_THIRST)
                self.game.player.stamina = player_data.get('stamina', PLAYER_MAX_STAMINA)
                self.game.player.temperature = player_data.get('temperature', PLAYER_MAX_TEMPERATURE)
                self.game.player.infection = player_data.get('infection', 0)
                self.game.player.bleeding = player_data.get('bleeding', False)
                self.game.player.cold = player_data.get('cold', False)
                self.game.player.infected = player_data.get('infected', False)
                self.game.player.exhausted = player_data.get('exhausted', False)
                self.game.player.sick = player_data.get('sick', False)
                
                # 加载背包
                self.game.player.inventory = self.load_inventory(player_data.get('inventory', []))
                self.game.player.hotbar = self.load_inventory(player_data.get('hotbar', []))
                self.game.player.selected_hotbar_slot = player_data.get('selected_hotbar_slot', 0)
            
            # 加载相机
            self.game.camera = Camera()
            if self.game.player:
                self.game.camera.update_immediate(
                    self.game.player.x - SCREEN_WIDTH // 2,
                    self.game.player.y - SCREEN_HEIGHT // 2
                )
            
            # 加载迷雾
            fog_data = save_data.get('fog')
            if fog_data:
                self.game.fog = FogSystem(self.game)
                # 恢复已探索区域
                for x, y in fog_data.get('explored', []):
                    if 0 <= x < self.game.fog.fog_width and 0 <= y < self.game.fog.fog_height:
                        self.game.fog.explored[x][y] = True
            else:
                self.game.fog = FogSystem(self.game)
            
            # 加载怪物
            self.game.monsters = []
            for monster_data in save_data.get('monsters', []):
                monster = Monster(
                    monster_data['x'],
                    monster_data['y'],
                    monster_data['monster_type'],
                    self.game
                )
                monster.health = monster_data.get('health', monster.max_health)
                self.game.monsters.append(monster)
            
            # 加载建筑
            self.game.buildings = []
            for building_data in save_data.get('buildings', []):
                building = Building(
                    building_data['x'],
                    building_data['y'],
                    building_data['building_type'],
                    self.game
                )
                building.health = building_data.get('health', building.max_health)
                
                # 建筑特定数据
                if building.building_type == 'storage_box':
                    building.inventory = self.load_inventory(building_data.get('inventory', []))
                
                if building.building_type == 'farmland':
                    building.crop = building_data.get('crop')
                    building.growth_stage = building_data.get('growth_stage', 0)
                    building.growth_progress = building_data.get('growth_progress', 0)
                    building.watered = building_data.get('watered', False)
                
                if building.building_type == 'campfire':
                    building.is_lit = building_data.get('is_lit', False)
                    building.fuel = building_data.get('fuel', 0)
                
                if building.building_type == 'trap':
                    building.triggered = building_data.get('triggered', False)
                
                self.game.buildings.append(building)
            
            # 加载物品
            self.game.items = []
            for item_data in save_data.get('items', []):
                item = Item(
                    item_data['x'],
                    item_data['y'],
                    item_data['item_name'],
                    item_data.get('count', 1)
                )
                self.game.items.append(item)
            
            # 生成地图资源（不重新生成，因为建筑和物品已经加载）
            self.game.map.generate_resources()
            
            return True
            
        except Exception as e:
            print(f"加载失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def load_inventory(self, inventory_data):
        """加载背包数据"""
        inventory = []
        for item_data in inventory_data:
            if item_data:
                inventory.append(item_data.copy())
            else:
                inventory.append(None)
        return inventory
    
    def get_save_info(self, slot=1):
        """获取存档信息"""
        save_file = os.path.join(self.save_dir, f'slot_{slot}.json')
        
        if not os.path.exists(save_file):
            return None
        
        try:
            with open(save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            return {
                'day': save_data.get('day', 1),
                'difficulty': save_data.get('difficulty', 'normal'),
                'save_time': save_data.get('save_time', 'Unknown')
            }
        except:
            return None
    
    def delete_save(self, slot=1):
        """删除存档"""
        save_file = os.path.join(self.save_dir, f'slot_{slot}.json')
        
        if os.path.exists(save_file):
            try:
                os.remove(save_file)
                return True
            except:
                return False
        return False
