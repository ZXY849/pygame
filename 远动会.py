import pygame
import sys
import random
import math

# 初始化pygame
pygame.init()

# 游戏窗口设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("沈阳冬季运动会 - 小学生版")

# 颜色定义
WHITE = (255, 255, 255)
BLUE = (135, 206, 235)  # 天空蓝
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (70, 130, 180)
RED = (255, 50, 50)
GREEN = (50, 205, 50)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BROWN = (139, 69, 19)
ICE_BLUE = (200, 230, 255)

# 字体
font_large = pygame.font.SysFont(None, 48)
font_medium = pygame.font.SysFont(None, 36)
font_small = pygame.font.SysFont(None, 24)

# 游戏状态
class GameState:
    def __init__(self):
        self.score = 0
        self.level = 1
        self.current_game = 0  # 0=选择游戏，1=滑雪，2=滑冰，3=冰壶，4=知识问答
        self.game_completed = [False, False, False, False]
        
    def add_score(self, points):
        self.score += points
        
    def next_level(self):
        self.level += 1

game_state = GameState()

# 运动员类
class Athlete:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 60
        self.color = RED
        self.speed = 5
        self.jumping = False
        self.jump_height = 0
        self.max_jump = 100
        
    def draw(self, surface):
        # 绘制运动员身体
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height), border_radius=10)
        
        # 绘制头部
        head_radius = 15
        pygame.draw.circle(surface, (255, 224, 189), 
                          (self.x + self.width // 2, self.y - head_radius), 
                          head_radius)
        
        # 如果跳跃，绘制跳跃效果
        if self.jumping:
            jump_y = self.y - self.jump_height
            pygame.draw.rect(surface, self.color, (self.x, jump_y, self.width, self.height), border_radius=10)
            pygame.draw.circle(surface, (255, 224, 189), 
                              (self.x + self.width // 2, jump_y - head_radius), 
                              head_radius)
            
    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < SCREEN_HEIGHT - self.height:
            self.y += self.speed
            
        # 跳跃控制
        if keys[pygame.K_SPACE] and not self.jumping:
            self.jumping = True
            self.jump_height = 0
            
        if self.jumping:
            self.jump_height += 8
            if self.jump_height >= self.max_jump:
                self.jumping = False
                self.jump_height = 0
                
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

# 障碍物类
class Obstacle:
    def __init__(self, x, y, obstacle_type="tree"):
        self.x = x
        self.y = y
        self.type = obstacle_type
        self.width = 40
        self.height = 60
        
    def draw(self, surface):
        if self.type == "tree":
            # 绘制树（滑雪障碍）
            pygame.draw.rect(surface, BROWN, (self.x + 15, self.y + 30, 10, 30))
            pygame.draw.circle(surface, GREEN, (self.x + 20, self.y + 20), 20)
        elif self.type == "rock":
            # 绘制岩石
            pygame.draw.circle(surface, GRAY, (self.x + 20, self.y + 30), 20)
        elif self.type == "flag":
            # 绘制旗门
            pygame.draw.rect(surface, RED, (self.x, self.y, 5, 40))
            pygame.draw.rect(surface, WHITE, (self.x + 5, self.y, 30, 20))
            
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

# 冰壶类
class curling_stone:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 25
        self.color = GRAY
        self.speed_x = 0
        self.speed_y = 0
        self.moving = False
        self.power = 0
        
    def draw(self, surface):
        # 绘制冰壶
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, DARK_BLUE, (int(self.x), int(self.y)), self.radius - 5)
        pygame.draw.circle(surface, RED, (int(self.x), int(self.y)), self.radius - 10)
        
    def update(self):
        if self.moving:
            self.x += self.speed_x
            self.y += self.speed_y
            
            # 减速效果
            self.speed_x *= 0.98
            self.speed_y *= 0.98
            
            # 边界检查
            if self.x < self.radius:
                self.x = self.radius
                self.speed_x = -self.speed_x * 0.5
            if self.x > SCREEN_WIDTH - self.radius:
                self.x = SCREEN_WIDTH - self.radius
                self.speed_x = -self.speed_x * 0.5
            if self.y < self.radius:
                self.y = self.radius
                self.speed_y = -self.speed_y * 0.5
            if self.y > SCREEN_HEIGHT - self.radius:
                self.y = SCREEN_HEIGHT - self.radius
                self.speed_y = -self.speed_y * 0.5
                
            # 停止条件
            if abs(self.speed_x) < 0.1 and abs(self.speed_y) < 0.1:
                self.moving = False
                
    def shoot(self, angle, power):
        self.moving = True
        self.power = power
        self.speed_x = math.cos(math.radians(angle)) * power * 0.5
        self.speed_y = math.sin(math.radians(angle)) * power * 0.5
        
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)

# 目标区域（冰壶靶心）
class Target:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 60
        
    def draw(self, surface):
        # 绘制靶心
        pygame.draw.circle(surface, RED, (self.x, self.y), self.radius)
        pygame.draw.circle(surface, WHITE, (self.x, self.y), self.radius - 20)
        pygame.draw.circle(surface, RED, (self.x, self.y), self.radius - 40)
        pygame.draw.circle(surface, BLUE, (self.x, self.y), 10)
        
    def contains(self, stone):
        distance = math.sqrt((stone.x - self.x) **​ 2 + (stone.y - self.y) ​** 2)
        return distance < self.radius

# 沈阳冬季运动会知识问答
winter_sports_questions = [
    {
        "question": "沈阳在2018年举办了哪个重要的冬季运动测试赛？",
        "options": ["A. 全国冬季运动会", "B. 冬奥会测试赛", "C. 亚洲冬季运动会", "D. 世界大学生冬季运动会"],
        "answer": "B",
        "hint": "这是为2022年北京冬奥会做的准备"
    },
    {
        "question": "以下哪个不是冰上运动项目？",
        "options": ["A. 速度滑冰", "B. 花样滑冰", "C. 冰壶", "D. 自由式滑雪"],
        "answer": "D",
        "hint": "自由式滑雪是在雪上进行的"
    },
    {
        "question": "冰壶比赛中，运动员用什么工具刷冰？",
        "options": ["A. 扫帚", "B. 拖把", "C. 冰刷", "D. 抹布"],
        "answer": "C",
        "hint": "这种工具有助于控制冰壶的滑行"
    },
    {
        "question": "短道速滑的跑道一圈有多长？",
        "options": ["A. 200米", "B. 400米", "C. 111.12米", "D. 500米"],
        "answer": "C",
        "hint": "这是一个比较短的椭圆形跑道"
    }
]

# 游戏选择界面
def draw_game_selection():
    screen.fill(BLUE)
    
    # 标题
    title = font_large.render("沈阳冬季运动会", True, WHITE)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))
    
    # 游戏选项
    games = [
        "1. 高山滑雪障碍赛 (按1)",
        "2. 速度滑冰竞速赛 (按2)", 
        "3. 冰壶精准投掷赛 (按3)",
        "4. 冬季运动知识问答 (按4)"
    ]
    
    for i, game_text in enumerate(games):
        text = font_medium.render(game_text, True, WHITE)
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 150 + i * 60))
        
    # 显示分数
    score_text = font_medium.render(f"当前分数: {game_state.score}  关卡: {game_state.level}", True, YELLOW)
    screen.blit(score_text, (20, 20))
    
    # 完成状态
    completed_text = font_small.render("已完成项目:", True, WHITE)
    screen.blit(completed_text, (20, SCREEN_HEIGHT - 100))
    
    for i in range(4):
        status = "✓" if game_state.game_completed[i] else "○"
        color = GREEN if game_state.game_completed[i] else WHITE
        status_text = font_small.render(f"{i+1}. {status}", True, color)
        screen.blit(status_text, (20 + i * 50, SCREEN_HEIGHT - 70))
        
    # 提示
    hint = font_small.render("选择一个游戏开始挑战！按ESC返回菜单", True, WHITE)
    screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 30))

# 游戏1：高山滑雪障碍赛
def game1_skiing():
    screen.fill(ICE_BLUE)
    
    # 绘制雪山背景
    pygame.draw.polygon(screen, WHITE, [(0, 300), (200, 100), (400, 200), (600, 50), (800, 250), (800, 600), (0, 600)])
    
    # 绘制滑雪道
    pygame.draw.rect(screen, WHITE, (0, 400, SCREEN_WIDTH, 200))
    
    # 游戏说明
    title = font_medium.render("高山滑雪障碍赛 - 避开树木和岩石！", True, DARK_BLUE)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 20))
    
    instruction = font_small.render("使用方向键移动，空格键跳跃，到达终点旗门获胜", True, DARK_BLUE)
    screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 60))
    
    # 创建运动员
    if not hasattr(game1_skiing, "athlete"):
        game1_skiing.athlete = Athlete(100, 450)
        game1_skiing.obstacles = []
        game1_skiing.finish_line = SCREEN_WIDTH - 100
        game1_skiing.game_over = False
        game1_skiing.won = False
        
        # 创建障碍物
        for i in range(10):
            obstacle_type = random.choice(["tree", "rock", "flag"])
            x = 200 + i * 60
            y = 450 + random.randint(-50, 50)
            game1_skiing.obstacles.append(Obstacle(x, y, obstacle_type))
    
    # 处理输入
    keys = pygame.key.get_pressed()
    game1_skiing.athlete.move(keys)
    
    # 检查碰撞
    athlete_rect = game1_skiing.athlete.get_rect()
    for obstacle in game1_skiing.obstacles:
        if athlete_rect.colliderect(obstacle.get_rect()):
            if obstacle.type == "flag":
                game1_skiing.won = True
                game1_skiing.game_over = True
            else:
                # 碰到障碍物，游戏结束
                game1_skiing.game_over = True
    
    # 检查是否到达终点
    if game1_skiing.athlete.x >= game1_skiing.finish_line:
        game1_skiing.won = True
        game1_skiing.game_over = True
    
    # 绘制障碍物
    for obstacle in game1_skiing.obstacles:
        obstacle.draw(screen)
    
    # 绘制运动员
    game1_skiing.athlete.draw(screen)
    
    # 绘制终点线
    pygame.draw.line(screen, RED, (game1_skiing.finish_line, 400), 
                    (game1_skiing.finish_line, 600), 5)
    
    # 游戏结束处理
    if game1_skiing.game_over:
        if game1_skiing.won:
            message = font_large.render("恭喜！滑雪挑战成功！", True, GREEN)
            screen.blit(message, (SCREEN_WIDTH // 2 - message.get_width() // 2, SCREEN_HEIGHT // 2))
            
            # 第一次完成时加分
            if not game_state.game_completed[0]:
                game_state.add_score(100)
                game_state.game_completed[0] = True
                game_state.next_level()
                
            continue_text = font_medium.render("按ESC返回游戏选择", True, WHITE)
            screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))
        else:
            message = font_large.render("撞到障碍物！游戏结束", True, RED)
            screen.blit(message, (SCREEN_WIDTH // 2 - message.get_width() // 2, SCREEN_HEIGHT // 2))
            
            retry_text = font_medium.render("按R重试，按ESC返回", True, WHITE)
            screen.blit(retry_text, (SCREEN_WIDTH // 2 - retry_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))

# 游戏2：速度滑冰竞速赛
def game2_speed_skating():
    screen.fill(LIGHT_BLUE)
    
    # 绘制冰场
    pygame.draw.rect(screen, ICE_BLUE, (100, 100, SCREEN_WIDTH - 200, SCREEN_HEIGHT - 200))
    pygame.draw.ellipse(screen, BLUE, (150, 150, SCREEN_WIDTH - 300, SCREEN_HEIGHT - 300), 3)
    
    # 游戏说明
    title = font_medium.render("速度滑冰竞速赛 - 在时间内滑完3圈！", True, DARK_BLUE)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 20))
    
    # 初始化游戏变量
    if not hasattr(game2_speed_skating, "initialized"):
        game2_speed_skating.initialized = True
        game2_speed_skating.skater = Athlete(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        game2_speed_skating.skater.speed = 8  # 滑冰更快
        game2_speed_skating.laps = 0
        game2_speed_skating.time_limit = 30 * 60  # 30秒（60帧/秒）
        game2_speed_skating.time_left = game2_speed_skating.time_limit
        game2_speed_skating.game_over = False
        game2_speed_skating.won = False
        game2_speed_skating.lap_positions = [
            (SCREEN_WIDTH // 2, 200),  # 起点/终点线
        ]
        game2_speed_skating.last_lap_check = pygame.time.get_ticks()
    
    # 处理输入
    keys = pygame.key.get_pressed()
    game2_speed_skating.skater.move(keys)
    
    # 更新时间
    game2_speed_skating.time_left -= 1
    
    # 检查圈数（简单的位置检测）
    current_time = pygame.time.get_ticks()
    if current_time - game2_speed_skating.last_lap_check > 1000:  # 每秒检查一次
        skater_center_x = game2_speed_skating.skater.x + game2_speed_skating.skater.width // 2
        skater_center_y = game2_speed_skating.skater.y + game2_speed_skating.skater.height // 2
        
        # 简单的位置检测（靠近起点线）
        if (abs(skater_center_x - SCREEN_WIDTH // 2) < 50 and 
            abs(skater_center_y - 200) < 50):
            game2_speed_skating.laps += 0.1  # 简化版，每次靠近都增加圈数
            game2_speed_skating.last_lap_check = current_time
    
    # 检查游戏状态
    if game2_speed_skating.laps >= 3:
        game2_speed_skating.won = True
        game2_speed_skating.game_over = True
    elif game2_speed_skating.time_left <= 0:
        game2_speed_skating.game_over = True
    
    # 绘制冰场标记
    pygame.draw.line(screen, RED, (SCREEN_WIDTH // 2 - 50, 200), 
                    (SCREEN_WIDTH // 2 + 50, 200), 3)
    
    # 绘制运动员
    game2_speed_skating.skater.draw(screen)
    
    # 显示游戏信息
    laps_text = font_medium.render(f"圈数: {min(3, game2_speed_skating.laps):.1f}/3", True, DARK_BLUE)
    screen.blit(laps_text, (20, 80))
    
    time_text = font_medium.render(f"剩余时间: {game2_speed_skating.time_left // 60}秒", True, DARK_BLUE)
    screen.blit(time_text, (SCREEN_WIDTH - 200, 80))
    
    # 游戏结束处理
    if game2_speed_skating.game_over:
        if game2_speed_skating.won:
            message = font_large.render("太棒了！速度滑冰挑战成功！", True, GREEN)
            screen.blit(message, (SCREEN_WIDTH // 2 - message.get_width() // 2, SCREEN_HEIGHT // 2))
            
            # 第一次完成时加分
            if not game_state.game_completed[1]:
                game_state.add_score(120)
                game_state.game_completed[1] = True
                game_state.next_level()
        else:
            message = font_large.render("时间到！未完成3圈", True, RED)
            screen.blit(message, (SCREEN_WIDTH // 2 - message.get_width() // 2, SCREEN_HEIGHT // 2))
        
        continue_text = font_medium.render("按ESC返回游戏选择", True, WHITE)
        screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))

# 游戏3：冰壶精准投掷赛
def game3_curling():
    screen.fill(ICE_BLUE)
    
    # 绘制冰壶场地
    pygame.draw.rect(screen, (230, 240, 255), (50, 50, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100))
    
    # 游戏说明
    title = font_medium.render("冰壶精准投掷赛 - 将冰壶投进靶心！", True, DARK_BLUE)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 20))
    
    # 初始化游戏变量
    if not hasattr(game3_curling, "initialized"):
        game3_curling.initialized = True
        game3_curling.stone = curling_stone(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        game3_curling.target = Target(SCREEN_WIDTH // 2, 200)
        game3_curling.shots = 3
        game3_curling.score = 0
        game3_curling.aiming = True
        game3_curling.angle = 0
        game3_curling.power = 0
        game3_curling.max_power = 100
        game3_curling.power_increasing = True
        game3_curling.game_over = False
    
    # 更新冰壶位置
    game3_curling.stone.update()
    
    # 瞄准阶段
    if game3_curling.aiming:
        # 角度控制
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            game3_curling.angle = (game3_curling.angle - 2) % 360
        if keys[pygame.K_RIGHT]:
            game3_curling.angle = (game3_curling.angle + 2) % 360
        
        # 力量控制（自动变化）
        if game3_curling.power_increasing:
            game3_curling.power += 1
            if game3_curling.power >= game3_curling.max_power:
                game3_curling.power_increasing = False
        else:
            game3_curling.power -= 1
            if game3_curling.power <= 0:
                game3_curling.power_increasing = True
        
        # 发射
        if keys[pygame.K_SPACE]:
            game3_curling.stone.shoot(game3_curling.angle, game3_curling.power)
            game3_curling.aiming = False
            game3_curling.shots -= 1
    
    # 检查冰壶是否停止
    if not game3_curling.stone.moving and not game3_curling.aiming:
        # 计分
        if game3_curling.target.contains(game3_curling.stone):
            points = 100 - int(abs(game3_curling.stone.x - game3_curling.target.x) / 2)
            game3_curling.score += max(10, points)
        
        # 准备下一次投掷或结束游戏
        if game3_curling.shots > 0:
            game3_curling.stone = curling_stone(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
            game3_curling.aiming = True
            game3_curling.power = 0
            game3_curling.power_increasing = True
        else:
            game3_curling.game_over = True
    
    # 绘制靶心
    game3_curling.target.draw(screen)
    
    # 绘制冰壶
    game3_curling.stone.draw(screen)
    
    # 绘制瞄准线
    if game3_curling.aiming:
        end_x = game3_curling.stone.x + math.cos(math.radians(game3_curling.angle)) * (50 + game3_curling.power)
        end_y = game3_curling.stone.y + math.sin(math.radians(game3_curling.angle)) * (50 + game3_curling.power)
        pygame.draw.line(screen, RED, (game3_curling.stone.x, game3_curling.stone.y), 
                        (end_x, end_y), 3)
        
        # 显示角度和力量
        angle_text = font_small.render(f"角度: {game3_curling.angle}°", True, BLACK)
        screen.blit(angle_text, (20, 80))
        
        power_text = font_small.render(f"力量: {game3_curling.power}", True, BLACK)
        screen.blit(power_text, (20, 110))
        
        instruction = font_small.render("左右键调整角度，空格键发射", True, DARK_BLUE)
        screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT - 40))
    
    # 显示游戏信息
    shots_text = font_medium.render(f"剩余投掷: {game3_curling.shots}", True, DARK_BLUE)
    screen.blit(shots_text, (SCREEN_WIDTH - 150, 80))
    
    score_text = font_medium.render(f"当前得分: {game3_curling.score}", True, DARK_BLUE)
    screen.blit(score_text, (SCREEN_WIDTH - 150, 120))
    
    # 游戏结束处理
    if game3_curling.game_over:
        message = font_large.render(f"冰壶比赛结束！得分: {game3_curling.score}", True, GREEN)
        screen.blit(message, (SCREEN_WIDTH // 2 - message.get_width() // 2, SCREEN_HEIGHT // 2))
        
        # 根据得分给予奖励
        if game3_curling.score >= 200 and not game_state.game_completed[2]:
            game_state.add_score(150)
            game_state.game_completed[2] = True
            game_state.next_level()
        elif game3_curling.score >= 100 and not game_state.game_completed[2]:
            game_state.add_score(100)
            game_state.game_completed[2] = True
            game_state.next_level()
        
        continue_text = font_medium.render("按ESC返回游戏选择", True, WHITE)
        screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))

# 游戏4：冬季运动知识问答
def game4_quiz():
    screen.fill(LIGHT_BLUE)
    
    # 初始化问答
    if not hasattr(game4_quiz, "initialized"):
        game4_quiz.initialized = True
        game4_quiz.current_question = 0
        game4_quiz.score = 0
        game4_quiz.show_hint = False
        game4_quiz.game_over = False
    
    # 获取当前问题
    if game4_quiz.current_question < len(winter_sports_questions):
        question_data = winter_sports_questions[game4_quiz.current_question]
        
        # 绘制问题
        title = font_medium.render(f"冬季运动知识问答 ({game4_quiz.current_question + 1}/{len(winter_sports_questions)})", 
                                  True, DARK_BLUE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        # 绘制问题文本
        question_text = font_medium.render(question_data["question"], True, BLACK)
        screen.blit(question_text, (SCREEN_WIDTH // 2 - question_text.get_width() // 2, 100))
        
        # 绘制选项
        for i, option in enumerate(question_data["options"]):
            option_text = font_small.render(option, True, DARK_BLUE)
            screen.blit(option_text, (SCREEN_WIDTH // 2 - option_text.get_width() // 2, 180 + i * 40))
        
        # 显示提示
        if game4_quiz.show_hint:
            hint_text = font_small.render(f"提示: {question_data['hint']}", True, GREEN)
            screen.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, 350))
        
        # 显示当前得分
        score_text = font_small.render(f"当前得分: {game4_quiz.score}", True, DARK_BLUE)
        screen.blit(score_text, (20, 20))
        
        # 操作说明
        instruction = font_small.render("按A/B/C/D选择答案，按H查看提示，按ESC返回", True, DARK_BLUE)
        screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT - 40))
    else:
        game4_quiz.game_over = True
    
    # 游戏结束处理
    if game4_quiz.game_over:
        screen.fill(LIGHT_BLUE)
        
        result_text = font_large.render("知识问答完成！", True, GREEN)
        screen.blit(result_text, (SCREEN_WIDTH // 2 - result_text.get_width() // 2, 100))
        
        final_score = game4_quiz.score
        score_text = font_medium.render(f"最终得分: {final_score}/{len(winter_sports_questions) * 25}", True, DARK_BLUE)
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 180))
        
        # 根据得分给予奖励
        if final_score >= 80 and not game_state.game_completed[3]:
            game_state.add_score(200)
            game_state.game_completed[3] = True
            game_state.next_level()
            bonus_text = font_medium.render("太棒了！你获得了满分奖励！", True, YELLOW)
            screen.blit(bonus_text, (SCREEN_WIDTH // 2 - bonus_text.get_width() // 2, 240))
        elif final_score >= 60 and not game_state.game_completed[3]:
            game_state.add_score(150)
            game_state.game_completed[3] = True
            game_state.next_level()
            bonus_text = font_medium.render("很好！你完成了知识问答！", True, GREEN)
            screen.blit(bonus_text, (SCREEN_WIDTH // 2 - bonus_text.get_width() // 2, 240))
        
        continue_text = font_medium.render("按ESC返回游戏选择", True, WHITE)
        screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 320))

# 主游戏循环
def main():
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN:
                # ESC键返回游戏选择
                if event.key == pygame.K_ESCAPE:
                    game_state.current_game = 0
                    
                # 游戏选择
                if game_state.current_game == 0:
                    if event.key == pygame.K_1:
                        game_state.current_game = 1
                    elif event.key == pygame.K_2:
                        game_state.current_game = 2
                    elif event.key == pygame.K_3:
                        game_state.current_game = 3
                    elif event.key == pygame.K_4:
                        game_state.current_game = 4
                
                # 游戏1重试
                if game_state.current_game == 1 and hasattr(game1_skiing, "game_over") and game1_skiing.game_over:
                    if event.key == pygame.K_r:
                        delattr(game1_skiing, "athlete")
                        delattr(game1_skiing, "obstacles")
                        delattr(game1_skiing, "game_over")
                        delattr(game1_skiing, "won")
                
                # 游戏4知识问答答案选择
                if game_state.current_game == 4 and not game4_quiz.game_over:
                    if event.key in [pygame.K_a, pygame.K_b, pygame.K_c, pygame.K_d]:
                        selected_answer = chr(event.key).upper()
                        question_data = winter_sports_questions[game4_quiz.current_question]
                        
                        if selected_answer == question_data["answer"]:
                            game4_quiz.score += 25
                        
                        game4_quiz.current_question += 1
                        game4_quiz.show_hint = False
                    
                    elif event.key == pygame.K_h:
                        game4_quiz.show_hint = True
        
        # 根据当前游戏状态绘制相应界面
        if game_state.current_game == 0:
            draw_game_selection()
        elif game_state.current_game == 1:
            game1_skiing()
        elif game_state.current_game == 2:
            game2_speed_skating()
        elif game_state.current_game == 3:
            game3_curling()
        elif game_state.current_game == 4:
            game4_quiz()
        
        # 更新显示
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
