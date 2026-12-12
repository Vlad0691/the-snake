from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Координаты центра экрана:
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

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
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(
        self,
        body_color=None,
        border_color=BORDER_COLOR,
    ):
        """
        Инициализирует базовые атрибуты игрового объекта.

        Args:
            body_color: RGB-кортеж цвета объекта.
            border_color: RGB-кортеж цвета границы ячейки.
        """
        self.position = CENTER_POSITION
        self.body_color = body_color
        self.border_color = border_color

    def draw_cell(self, position):
        """
        Рисует одну клетку сетки с рамкой по координатам position.

        Args:
            position: координаты (x, y) верхнего левого угла клетки.
        """
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, self.border_color, rect, 1)

    def draw(self):
        """Отвечает за отрисовку объекта. Реализуется в наследниках."""
        raise NotImplementedError(
            'Метод draw должен быть реализован в дочернем классе.'
        )


class Apple(GameObject):
    """Класс яблока: хранит позицию и умеет рисоваться."""

    def __init__(
        self,
        body_color=APPLE_COLOR,
        border_color=BORDER_COLOR,
        occupied=(CENTER_POSITION,),
    ):
        """
        Инициализирует яблоко в случайной свободной точке.

        Args:
            body_color: RGB-кортеж цвета яблока.
            border_color: RGB-кортеж цвета границы ячейки.
            occupied: последовательность занятых клеток, куда яблоко
                не должно попасть.
        """
        super().__init__(body_color, border_color)
        self.randomize_position(occupied)

    def randomize_position(self, occupied):
        """
        Устанавливает случайную позицию, не занятую объектами из occupied.

        Args:
            occupied: последовательность координат, которые нужно исключить.
        """
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied:
                return

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        self.draw_cell(self.position)


class Stone(GameObject):
    """Класс камня-препятствия: занимает несколько клеток поля."""

    def __init__(
        self,
        body_color=STONE_COLOR,
        border_color=BORDER_COLOR,
        occupied=(CENTER_POSITION,),
    ):
        """
        Инициализирует камень в случайной свободной точке.

        Args:
            body_color: RGB-кортеж цвета камня.
            border_color: RGB-кортеж цвета границы ячейки.
            occupied: последовательность занятых клеток.
        """
        super().__init__(body_color, border_color)
        self.cells = []
        self.randomize_position(occupied)

    def randomize_position(self, occupied):
        """
        Устанавливает случайную позицию и размер камня.

        Args:
            occupied: последовательность координат, которые нужно исключить.
        """
        while True:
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
            if all(cell not in occupied for cell in self.cells):
                return

    def draw(self):
        """Отрисовывает все клетки камня на игровом поле."""
        for cell in self.cells:
            self.draw_cell(cell)


class Snake(GameObject):
    """Класс змейки: движение, рост, отрисовка, сброс."""

    def __init__(
        self,
        body_color=SNAKE_COLOR,
        border_color=BORDER_COLOR,
    ):
        """
        Инициализирует змейку: длину, позиции, направление и цвет.

        Args:
            body_color: RGB-кортеж цвета змейки.
            border_color: RGB-кортеж цвета границы ячейки.
        """
        super().__init__(body_color, border_color)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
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
        self.last = (
            self.positions.pop()
            if len(self.positions) > self.length
            else None
        )

    def draw(self):
        """Отрисовывает все сегменты змейки и затирает след хвоста."""
        for position in self.positions[:-1]:
            self.draw_cell(position)

        head_position = self.get_head_position()
        self.draw_cell(head_position)

        if self.last:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice((UP, DOWN, LEFT, RIGHT))
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """
    Обрабатывает нажатия клавиш и задаёт следующее направление.

    Args:
        game_object: объект змейки, чьё направление нужно изменить.
    """
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def get_occupied_cells(snake, stones):
    """
    Возвращает множество клеток, занятых змейкой и камнями.

    Args:
        snake: объект змейки.
        stones: список камней.

    Returns:
        set[tuple[int, int]]: занятые координаты клеток.
    """
    occupied = set(snake.positions)
    for stone in stones:
        occupied.update(stone.cells)
    return occupied


def main():
    """Основной игровой цикл."""
    pg.init()

    snake = Snake()
    stones = []
    for _ in range(STONES_COUNT):
        stones.append(Stone(occupied=get_occupied_cells(snake, stones)))

    apple = Apple(occupied=get_occupied_cells(snake, stones))

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()
        hit_self = head in snake.positions[1:]
        hit_stone = any(head in stone.cells for stone in stones)

        if hit_self or hit_stone:
            snake.reset()
            for stone in stones:
                stone.randomize_position(
                    get_occupied_cells(snake, stones)
                )
            occupied = get_occupied_cells(snake, stones)
            apple.randomize_position(occupied)
            screen.fill(BOARD_BACKGROUND_COLOR)
            continue

        if head == apple.position:
            snake.length += 1
            occupied = get_occupied_cells(snake, stones)
            apple.randomize_position(occupied)

        for stone in stones:
            stone.draw()
        apple.draw()
        snake.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
