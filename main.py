import pygame
from aco_engine import ACOEngine

# ================== CẤU HÌNH ==================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

COLOR_BACKGROUND = (20, 20, 40)
COLOR_CITY = (255, 100, 100)
COLOR_BEST_TOUR = (255, 204, 0)
COLOR_PHEROMONE = (230, 230, 255)   # trắng mờ
COLOR_TEXT = (255, 255, 255)

# Màu cho 5 con đầu tiên
ANT_COLORS = [
    (0, 255, 0),
    (0, 200, 255),
    (255, 100, 255),
    (255, 180, 0),
    (150, 255, 150),
]

NUM_CITIES = 20
NUM_ANTS = 30
ALPHA = 1.0
BETA = 3.0
RHO = 0.5
Q = 100.0

# ================== MAIN GAME ==================
def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Kiến Vương: Con Đường Tối Ưu 🐜")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 18)

    engine = ACOEngine(NUM_CITIES, NUM_ANTS, ALPHA, BETA, RHO, Q)
    engine.initialize(SCREEN_WIDTH, SCREEN_HEIGHT)

    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False

        # === CẬP NHẬT TRẠNG THÁI HỆ THỐNG ===
        engine.update()

        # === VẼ GIAO DIỆN ===
        screen.fill(COLOR_BACKGROUND)

        # --- Vẽ pheromone (đường trắng mờ) ---
        # Hiển thị suốt quá trình, nhưng chỉ thật sự rõ ở các thế hệ sau
        # --- Hiển thị pheromone (tự nhiên, dịu hơn) ---
# --- Hiển thị pheromone (rất dịu, chỉ rõ khi đậm) ---
# --- Hiển thị pheromone ---
# Khi 5 con đầu tiên đang chạy, chỉ vẽ mờ rất nhẹ
        for i in range(engine.num_cities):
            for j in range(i + 1, engine.num_cities):
                val = engine.pheromone_matrix[i][j]
                val = max(0.0, min(val, 3.0))

                # Nếu vẫn đang ở giai đoạn demo (thế hệ 0, 5 con đầu)
                if engine.generation == 0 and engine.current_animating_index < engine.animating_ants:
                    alpha = int((val ** 2) * 10)  # gần như mờ hoàn toàn
                else:
                    alpha = int((val ** 2) * 45)  # sáng hơn ở các thế hệ sau

                alpha = max(0, min(alpha, 120))
                if alpha > 15:
                    p1 = (engine.cities[i].x, engine.cities[i].y)
                    p2 = (engine.cities[j].x, engine.cities[j].y)
                    pygame.draw.line(screen, (*COLOR_PHEROMONE, alpha), p1, p2, 1)

        # --- Vẽ đường của các con demo (5 con đầu tiên) ---
        if engine.generation == 0 and engine.demo_paths:
            for idx, path in enumerate(engine.demo_paths):
                color = ANT_COLORS[idx % len(ANT_COLORS)]
                pts = [(engine.cities[i].x, engine.cities[i].y) for i in path]
                pygame.draw.lines(screen, color, False, pts, 2)

        # --- 5 con đầu tiên đang di chuyển ---
        if engine.generation == 0 and engine.current_animating_index < engine.animating_ants:
            idx = engine.current_animating_index
            ant = engine.ants[idx]
            color = ANT_COLORS[idx % len(ANT_COLORS)]
            tour = ant.tour

            if len(tour) > 0:
                current_city = engine.cities[tour[-1]]

                if hasattr(engine, "next_city"):
                    next_city = engine.cities[engine.next_city]
                    t = engine.progress
                    x = current_city.x + (next_city.x - current_city.x) * t
                    y = current_city.y + (next_city.y - current_city.y) * t
                else:
                    x, y = current_city.x, current_city.y

                if len(tour) > 1:
                    points = [(engine.cities[i].x, engine.cities[i].y) for i in tour]
                    pygame.draw.lines(screen, color, False, points, 2)

                pygame.draw.circle(screen, color, (int(x), int(y)), 7)

        # --- Best tour (vàng) ---
        if engine.best_tour:
            pts = [(engine.cities[i].x, engine.cities[i].y) for i in engine.best_tour]
            pygame.draw.lines(screen, COLOR_BEST_TOUR, True, pts, 4)

        # --- Vẽ thành phố ---
        for city in engine.cities:
            pygame.draw.circle(screen, COLOR_CITY, (city.x, city.y), 6)

        # --- Hiển thị thông tin ---
        info = (
            f"Thế hệ: {engine.generation}  |  Kiến: {engine.current_ant_index}/{engine.num_ants}  "
            f"|  Best: {engine.best_tour_length:.2f}"
        )
        screen.blit(font.render(info, True, COLOR_TEXT), (10, 10))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
