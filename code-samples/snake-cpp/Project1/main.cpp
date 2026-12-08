#include <iostream>
#include <windows.h>
#include <conio.h>
using namespace std;

#define H 28
#define W 60

const int dir[4][2] = {
	{-1, 0}, // Up
	{0, 1},  // Right
	{1, 0},  // Down
	{0, -1}  // Left
};
enum BlockType {
	EMPTY = 0,
	FOOD = 1,
};

struct Map {
	BlockType data[H][W];
	bool hasFood;
};

void initMap(Map& map) {
	for (int y = 0; y < H; ++y) {
		for (int x = 0; x < W; ++x) {
			map.data[y][x] = EMPTY;
		}
	}
		map.hasFood = false;
}
void drawMap(Map& map) {
	system("cls");
	cout << "┏";
	for (int x = 0; x < W; ++x) {
		cout << "━";
	}
	cout << "┓" << endl;
	for (int y = 1; y < H; ++y) {
		cout << "┃";
		for (int x = 0; x < W; ++x) {
			if (map.data[y][x] == EMPTY) {
				cout << " ";
			}
			
		}
		cout << "┃"<<endl;
	}
	cout << "┗";
	for (int x = 0; x < W; ++x) {
		cout << "━";
	}
	cout << "┛";
}

struct Pos {
	int x;
	int y;
};

struct Snake {
	Pos snake[H * W];
	int dir;
	int length;
	int lastMoveTime = 0;
	int moveFrequency = 200;
};

void initSnake(Snake& snake) {
	snake.length = 3;
	snake.dir = 1;
	snake.snake[0] = { W / 2, H / 2 };
	snake.snake[1] = { W / 2 - 1, H / 2 };
	snake.snake[2] = { W / 2 - 2, H / 2 };
}

void drawUnit(Pos p, const char unit[]) {
	COORD coord;
	HANDLE hOutput = GetStdHandle(STD_OUTPUT_HANDLE);
	coord.X = p.x + 1;
	coord.Y = p.y + 1;
	SetConsoleCursorPosition(hOutput, coord);
	cout << unit;
}
void HideCursor() {
	CONSOLE_CURSOR_INFO cursor_info = { 1, 0 };
	SetConsoleCursorInfo(GetStdHandle(STD_OUTPUT_HANDLE), &cursor_info);
}

void drawSnake(Snake& snake) {
	for (int i = 0; i < snake.length; ++i) {
		drawUnit(snake.snake[i], "■");
	}
}

bool checkOutOfBound(Pos p) {
	if (p.x <= 0 || p.x >= W + 1) {
		return true;
	}
	if (p.y <= 0 || p.y >= H + 1) {
		return true;
	}
	return false;
}

void CheckEatFood(Snake& snk, Pos tail, Map& map) {
	Pos head = snk.snake[0];
	if (map.data[head.y][head.x] == FOOD) {
		snk.snake[snk.length++] = tail;
		map.data[head.y][head.x] = EMPTY;
		map.hasFood = false;
		drawUnit(tail, "■");
	}
}
void moveSnake(Snake& snk) {
	for (int i = snk.length - 1; i >= 1;i--) {
		snk.snake[i] = snk.snake[i - 1];

	}
	snk.snake[0].y += dir[snk.dir][0];
	snk.snake[0].x += dir[snk.dir][1];
}

bool doMove(Snake& snake, Map& map) {
	Pos tail = snake.snake[snake.length - 1];
	drawUnit(tail, " ");
	moveSnake(snake);
	if (checkOutOfBound(snake.snake[0])) {
		return false;
	}
	CheckEatFood(snake, tail, map);
	drawUnit(snake.snake[0], "■");
	return true;
}

bool checkSnakeMove(Snake& snake, Map& map) {
	int curTime = GetTickCount();
	if (curTime - snake.lastMoveTime > snake.moveFrequency) {
		if (false == doMove(snake, map)) {
			return false;
		}
		snake.lastMoveTime = curTime;
	}
	return true;
	
}

void checkChangeDir(Snake& snk) {
	if (_kbhit()) {
		switch (_getch()) {
			case 'w':
				if (snk.dir != 2) {
					snk.dir = 0;
				}
				break;
			case 'd':
				if (snk.dir != 3) {
					snk.dir = 1;
				}
				break;
			case 's':
				if (snk.dir != 0) {
					snk.dir = 2;
				}
				break;
			case 'a':
				if (snk.dir != 1) {
					snk.dir = 3;
				}
				break;
			default:
				break;
		}
	}
}
void checkFoodGenerate(Snake& snk, Map& map) {
	if (false == map.hasFood) {
		while (1) {
			int x = rand() % W;
			int y = rand() % H;
			int i = 0;
			while (i < snk.length) {
				if (x == snk.snake[i].x && y == snk.snake[i].y) {
					break;
				}
				++i;
			}
			if (i == snk.length) {
				map.data[y][x] = FOOD;
				map.hasFood = true;
				drawUnit({ x,y }, "●");
				return;
			}
		}
	}
}
void initGame(Snake& snk, Map& map) {
	HideCursor();
	initMap(map);
	drawMap(map);
	initSnake(snk);
	drawSnake(snk);
}

int main() {
	Map map;
	Snake snk;
	initGame(snk, map);
	while (1) {
		checkChangeDir(snk);
		if (false == checkSnakeMove(snk, map)) {
			break;
		}
		checkFoodGenerate(snk, map);
	}
	drawUnit({ W / 2 - 4, H / 2 }, "GAME OVER");
	while(1){}
	return 0;
}