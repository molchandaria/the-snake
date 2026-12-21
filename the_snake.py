"""Игра Изгиб Питона."""

from random import choice, randint

import pygame

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20

GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

SPEED = 10

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Изгиб Питона')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self, position=CENTER_POSITION, body_color=None):
        """Задать изначальные координаты и цвет."""
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Нарисовать объект."""
        raise NotImplementedError('Метод нужно реализовать в дочернем классе.')


class Apple(GameObject):
    """Класс яблока."""

    def __init__(self, position=CENTER_POSITION, body_color=APPLE_COLOR,
                 occupied=()):
        """Задать цвет и место яблока."""
        super().__init__(position, body_color)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Выбор случайной клетки."""
        if len(occupied) >= GRID_WIDTH * GRID_HEIGHT:
            return

        while True:
            x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
            y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE

            if (x, y) not in occupied:
                self.position = (x, y)
                break

    def draw(self):
        """Нарисовать яблоко."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)


class Snake(GameObject):
    """Класс змейки."""

    def __init__(self, position=CENTER_POSITION, body_color=SNAKE_COLOR):
        """Задать начальную змейку."""
        super().__init__(position, body_color)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def update_direction(self):
        """Обновить направление движения."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Переместить змейку на одну клетку."""
        x, y = self.get_head_position()
        dx, dy = self.direction

        x = (x + dx * GRID_SIZE) % SCREEN_WIDTH
        y = (y + dy * GRID_SIZE) % SCREEN_HEIGHT

        self.positions.insert(0, (x, y))
        self.last = (
            self.positions.pop()
            if len(self.positions) > self.length else None
        )

    def draw(self):
        """Нарисовать змейку и убрать её след."""
        if self.last is not None:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)

        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect, 1)

    def reset(self):
        """Вернуть змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None


def handle_keys(snake):
    """Обработать нажатия клавиш."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and snake.direction != DOWN:
                snake.next_direction = UP

            elif event.key == pygame.K_DOWN and snake.direction != UP:
                snake.next_direction = DOWN

            elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                snake.next_direction = LEFT

            elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                snake.next_direction = RIGHT


def main():
    """Запуск игрового цикла."""
    screen.fill(BOARD_BACKGROUND_COLOR)

    snake = Snake()
    apple = Apple(occupied=snake.positions)

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()

        if head == apple.position:
            snake.length += 1

            if snake.length == GRID_WIDTH * GRID_HEIGHT:
                snake.reset()
                screen.fill(BOARD_BACKGROUND_COLOR)

            apple.randomize_position(snake.positions)

        elif head in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

            if apple.position in snake.positions:
                apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()

        pygame.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
