from random import choice, randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки:
BORDER_COLOR = (93, 216, 228)

# Цвет яблока:
APPLE_COLOR = (255, 0, 0)

# Цвет змейки:
SNAKE_COLOR = (0, 255, 0)

# Цвет камня:
STONE_COLOR = (128, 128, 128)

# Скорость движения змейки:
SPEED = 8

# Количество камней на поле и диапазон их размера:
STONES_COUNT = 3
STONE_MIN_SIZE = 1
STONE_MAX_SIZE = 3

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self):
        """Инициализирует позицию объекта в центре экрана."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = None

    def draw(self):
        """Отвечает за отрисовку объекта. Переопределяется в наследниках."""
        pass


class Apple(GameObject):
    """Класс яблока: хранит позицию и умеет рисоваться."""

    def __init__(self):
        """Инициализирует яблоко красного цвета в случайной точке поля."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position()

    def randomize_position(self, occupied=None):
        """
        Устанавливает случайную позицию яблока в пределах поля.

        Args:
            occupied: список занятых клеток, куда яблоко не должно попасть.
        """
        while True:
            position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if occupied is None or position not in occupied:
                self.position = position
                return

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Stone(GameObject):
    """Класс камня-препятствия: занимает несколько клеток поля."""

    def __init__(self):
        """Инициализирует камень серого цвета в случайной точке поля."""
        super().__init__()
        self.body_color = STONE_COLOR
        self.cells = []
        self.randomize_position()

    def randomize_position(self):
        """Устанавливает случайную позицию и размер камня."""
        width = randint(STONE_MIN_SIZE, STONE_MAX_SIZE)
        height = randint(STONE_MIN_SIZE, STONE_MAX_SIZE)
        max_x = GRID_WIDTH - width
        max_y = GRID_HEIGHT - height
        start_x = randint(0, max_x) * GRID_SIZE
        start_y = randint(0, max_y) * GRID_SIZE
        self.position = (start_x, start_y)
        self.cells = [
            (start_x + dx * GRID_SIZE, start_y + dy * GRID_SIZE)
            for dx in range(width)
            for dy in range(height)
        ]

    def draw(self):
        """Отрисовывает все клетки камня на игровом поле."""
        for cell in self.cells:
            rect = pygame.Rect(cell, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс змейки: движение, рост, отрисовка, сброс."""

    def __init__(self):
        """Инициализирует змейку: длину, позиции, направление и цвет."""
        super().__init__()
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.body_color = SNAKE_COLOR
        self.last = None

    def get_head_position(self):
        """
        Возвращает координаты головы змейки.

        Returns:
            tuple[int, int]: координаты (x, y) головы.
        """
        return self.positions[0]

    def update_direction(self):
        """Применяет следующее направление движения, выбранное игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку на одну клетку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Отрисовывает все сегменты змейки и затирает след хвоста."""
        for position in self.positions[:-1]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = choice((UP, DOWN, LEFT, RIGHT))
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """
    Обрабатывает нажатия клавиш и задаёт следующее направление.

    Args:
        game_object: объект змейки, чьё направление нужно изменить.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def get_occupied_cells(snake, stones):
    """Возвращает множество клеток, занятых змейкой и камнями."""
    occupied = set(snake.positions)
    for stone in stones:
        occupied.update(stone.cells)
    return occupied


def create_stones():
    """Создаёт камни так, чтобы они не пересекались друг с другом."""
    stones = []
    occupied = set()
    while len(stones) < STONES_COUNT:
        stone = Stone()
        if occupied.isdisjoint(stone.cells):
            stones.append(stone)
            occupied.update(stone.cells)
    return stones


def main():
    """Основной игровой цикл."""
    pygame.init()

    snake = Snake()
    stones = create_stones()
    apple = Apple()
    apple.randomize_position(get_occupied_cells(snake, stones))

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()

        snake_collision = head in snake.positions[1:]
        stone_collision = any(head in stone.cells for stone in stones)

        if snake_collision or stone_collision:
            snake.reset()
            stones = create_stones()
            apple.randomize_position(get_occupied_cells(snake, stones))
            screen.fill(BOARD_BACKGROUND_COLOR)
            continue

        if head == apple.position:
            snake.length += 1
            apple.randomize_position(get_occupied_cells(snake, stones))

        for stone in stones:
            stone.draw()
        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
