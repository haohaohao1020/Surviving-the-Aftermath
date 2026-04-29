class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.target_x = 0
        self.target_y = 0
        self.smoothness = 0.1
    
    def update(self, target_x, target_y):
        """更新相机位置"""
        self.target_x = target_x
        self.target_y = target_y
        
        # 平滑移动
        self.x += (self.target_x - self.x) * self.smoothness
        self.y += (self.target_y - self.y) * self.smoothness
    
    def update_immediate(self, target_x, target_y):
        """立即更新相机位置"""
        self.x = target_x
        self.y = target_y
        self.target_x = target_x
        self.target_y = target_y
    
    def get_screen_position(self, world_x, world_y):
        """将世界坐标转换为屏幕坐标"""
        screen_x = world_x - self.x
        screen_y = world_y - self.y
        return screen_x, screen_y
    
    def get_world_position(self, screen_x, screen_y):
        """将屏幕坐标转换为世界坐标"""
        world_x = screen_x + self.x
        world_y = screen_y + self.y
        return world_x, world_y
