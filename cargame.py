import pygame
import math
import random

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

class Car:
    def __init__(self, x, y, color=RED):
        self.x = x
        self.y = y
        self.angle = 0
        self.speed = 0
        self.max_speed = 8
        self.acceleration = 0.3
        self.deceleration = 0.2
        self.turn_speed = 5
        self.color = color
        self.width = 30
        self.height = 15
        self.rect = pygame.Rect(x - self.width//2, y - self.height//2, self.width, self.height)
        
    def update(self, keys):
        # Handle input
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.speed = min(self.speed + self.acceleration, self.max_speed)
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.speed = max(self.speed - self.acceleration, -self.max_speed/2)
        else:
            # Natural deceleration
            if self.speed > 0:
                self.speed = max(0, self.speed - self.deceleration)
            elif self.speed < 0:
                self.speed = min(0, self.speed + self.deceleration)
        
        # Turning (only when moving)
        if abs(self.speed) > 0.1:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.angle -= self.turn_speed * (abs(self.speed) / self.max_speed)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.angle += self.turn_speed * (abs(self.speed) / self.max_speed)
        
        # Update position based on angle and speed
        self.x += self.speed * math.cos(math.radians(self.angle))
        self.y += self.speed * math.sin(math.radians(self.angle))
        
        # Keep car on screen
        self.x = max(self.width//2, min(SCREEN_WIDTH - self.width//2, self.x))
        self.y = max(self.height//2, min(SCREEN_HEIGHT - self.height//2, self.y))
        
        # Update rect for collision detection
        self.rect.center = (self.x, self.y)
    
    def draw(self, screen):
        # Create car surface
        car_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.ellipse(car_surface, self.color, (0, 0, self.width, self.height))
        pygame.draw.ellipse(car_surface, BLACK, (0, 0, self.width, self.height), 2)
        
        # Add direction indicator
        pygame.draw.circle(car_surface, WHITE, (self.width - 5, self.height//2), 3)
        
        # Rotate the car
        rotated_car = pygame.transform.rotate(car_surface, -self.angle)
        
        # Get the rect and center it on the car's position
        rotated_rect = rotated_car.get_rect(center=(self.x, self.y))
        
        # Draw the rotated car
        screen.blit(rotated_car, rotated_rect)

class Obstacle:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = GRAY
    
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)

class PowerUp:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x-10, y-10, 20, 20)
        self.color = YELLOW
        self.collected = False
    
    def draw(self, screen):
        if not self.collected:
            pygame.draw.circle(screen, self.color, (self.x, self.y), 10)
            pygame.draw.circle(screen, BLACK, (self.x, self.y), 10, 2)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Car Racing Game")
        self.clock = pygame.time.Clock()
        self.running = True
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Game objects
        self.car = Car(100, SCREEN_HEIGHT//2)
        self.obstacles = self.create_obstacles()
        self.power_ups = self.create_power_ups()
        
        # Game stats
        self.score = 0
        self.lap_time = 0
        self.start_time = pygame.time.get_ticks()
        
        # Track checkpoints for lap counting
        self.checkpoints = [
            pygame.Rect(50, SCREEN_HEIGHT//2 - 50, 100, 100),  # Start/finish
            pygame.Rect(SCREEN_WIDTH - 150, 50, 100, 100),     # Top right
            pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 150, 100, 100),  # Bottom right
            pygame.Rect(50, SCREEN_HEIGHT - 150, 100, 100)     # Bottom left
        ]
        self.current_checkpoint = 0
        self.laps_completed = 0
        
    def create_obstacles(self):
        obstacles = []
        # Create track boundaries and obstacles
        obstacles.extend([
            # Outer walls
            Obstacle(0, 0, SCREEN_WIDTH, 20),  # Top wall
            Obstacle(0, SCREEN_HEIGHT-20, SCREEN_WIDTH, 20),  # Bottom wall
            Obstacle(0, 0, 20, SCREEN_HEIGHT),  # Left wall
            Obstacle(SCREEN_WIDTH-20, 0, 20, SCREEN_HEIGHT),  # Right wall
            
            # Inner track obstacles
            Obstacle(300, 150, 100, 30),
            Obstacle(600, 300, 30, 150),
            Obstacle(400, 500, 150, 30),
            Obstacle(150, 350, 30, 100),
            Obstacle(750, 100, 80, 40),
        ])
        return obstacles
    
    def create_power_ups(self):
        power_ups = []
        positions = [(200, 100), (500, 150), (800, 300), (300, 450), (700, 550)]
        for pos in positions:
            power_ups.append(PowerUp(pos[0], pos[1]))
        return power_ups
    
    def check_collisions(self):
        # Check obstacle collisions
        for obstacle in self.obstacles:
            if self.car.rect.colliderect(obstacle.rect):
                # Simple bounce back
                self.car.speed *= -0.5
                return True
        
        # Check power-up collisions
        for power_up in self.power_ups:
            if not power_up.collected and self.car.rect.colliderect(power_up.rect):
                power_up.collected = True
                self.score += 100
                self.car.max_speed = min(self.car.max_speed + 0.5, 12)  # Speed boost
        
        return False
    
    def check_checkpoints(self):
        if self.car.rect.colliderect(self.checkpoints[self.current_checkpoint]):
            self.current_checkpoint = (self.current_checkpoint + 1) % len(self.checkpoints)
            if self.current_checkpoint == 0:  # Completed a lap
                self.laps_completed += 1
                self.score += 1000
                # Reset power-ups
                for power_up in self.power_ups:
                    power_up.collected = False
    
    def draw_track(self):
        # Draw track lines
        pygame.draw.lines(self.screen, WHITE, True, [
            (40, 40), (SCREEN_WIDTH-40, 40), 
            (SCREEN_WIDTH-40, SCREEN_HEIGHT-40), (40, SCREEN_HEIGHT-40)
        ], 3)
        
        # Draw start/finish line
        for i in range(0, 100, 20):
            color = WHITE if (i//20) % 2 == 0 else BLACK
            pygame.draw.rect(self.screen, color, (50, SCREEN_HEIGHT//2 - 50 + i, 50, 20))
        
        # Draw checkpoints (for debugging - can be removed)
        for i, checkpoint in enumerate(self.checkpoints):
            color = GREEN if i == self.current_checkpoint else BLUE
            pygame.draw.rect(self.screen, color, checkpoint, 3)
    
    def draw_hud(self):
        # Speed indicator
        speed_text = self.small_font.render(f"Speed: {abs(self.car.speed):.1f}", True, WHITE)
        self.screen.blit(speed_text, (10, 10))
        
        # Score
        score_text = self.small_font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 35))
        
        # Laps
        lap_text = self.small_font.render(f"Laps: {self.laps_completed}", True, WHITE)
        self.screen.blit(lap_text, (10, 60))
        
        # Current time
        current_time = (pygame.time.get_ticks() - self.start_time) / 1000
        time_text = self.small_font.render(f"Time: {current_time:.1f}s", True, WHITE)
        self.screen.blit(time_text, (10, 85))
        
        # Instructions
        instructions = [
            "WASD or Arrow Keys to move",
            "Collect yellow power-ups for speed boost",
            "Complete laps by hitting all checkpoints"
        ]
        for i, instruction in enumerate(instructions):
            text = self.small_font.render(instruction, True, WHITE)
            self.screen.blit(text, (SCREEN_WIDTH - 350, 10 + i * 25))
    
    def run(self):
        while self.running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        # Reset game
                        self.car = Car(100, SCREEN_HEIGHT//2)
                        self.power_ups = self.create_power_ups()
                        self.score = 0
                        self.current_checkpoint = 0
                        self.laps_completed = 0
                        self.start_time = pygame.time.get_ticks()
            
            # Get current key states
            keys = pygame.key.get_pressed()
            
            # Update game objects
            self.car.update(keys)
            self.check_collisions()
            self.check_checkpoints()
            
            # Update score based on movement
            if abs(self.car.speed) > 1:
                self.score += 1
            
            # Draw everything
            self.screen.fill(DARK_GRAY)  # Track surface
            self.draw_track()
            
            # Draw obstacles
            for obstacle in self.obstacles:
                obstacle.draw(self.screen)
            
            # Draw power-ups
            for power_up in self.power_ups:
                power_up.draw(self.screen)
            
            # Draw car
            self.car.draw(self.screen)
            
            # Draw HUD
            self.draw_hud()
            
            # Draw reset instruction
            reset_text = self.small_font.render("Press 'R' to reset", True, WHITE)
            self.screen.blit(reset_text, (SCREEN_WIDTH//2 - 70, SCREEN_HEIGHT - 30))
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()