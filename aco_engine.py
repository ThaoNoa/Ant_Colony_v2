import random
import math
from city import City
from ant import Ant


class ACOEngine:
    def __init__(self, num_cities, num_ants, alpha, beta, rho, q):
        # --- Tham số chính ---
        self.num_cities = num_cities
        self.num_ants = num_ants
        self.alpha = alpha
        self.beta = beta
        self.rho = rho
        self.q = q

        # --- Cấu trúc dữ liệu ---
        self.cities = []
        self.ants = []
        self.distance_matrix = []
        self.pheromone_matrix = []

        # --- Best tour ---
        self.best_tour = []
        self.best_tour_length = float("inf")
        self.new_best_tour_found = False

        # --- Animation setup ---
        self.animating_ants = 5
        self.current_animating_index = 0
        self.progress = 0.0
        self.speed = 0.01              # tốc độ mặc định
        self.switch_delay = 1        # số frame chờ giữa các con
        self.switch_counter = 0
        self.generation = 0
        self.last_ant_tour = []
        self.demo_paths = []

        # --- ACO trạng thái ---
        self.current_ant_index = 0
        self.waiting_for_next_ant = False
        self.ant_wait_counter = 0
        self.ant_delay = 10            # chờ giữa 2 con kiến (frame)
        self.waiting_for_next_gen = False
        self.generation_wait_counter = 0
        self.generation_delay = 10     # chờ giữa 2 thế hệ (frame)

    # ============================================================
    #  KHỞI TẠO
    # ============================================================
    def initialize(self, width, height):
        # Tạo thành phố ngẫu nhiên
        for _ in range(self.num_cities):
            x = random.randint(30, width - 30)
            y = random.randint(30, height - 30)
            self.cities.append(City(x, y))

        # Ma trận khoảng cách
        self.distance_matrix = [
            [0.0 for _ in range(self.num_cities)] for _ in range(self.num_cities)
        ]
        for i in range(self.num_cities):
            for j in range(self.num_cities):
                dx = self.cities[i].x - self.cities[j].x
                dy = self.cities[i].y - self.cities[j].y
                self.distance_matrix[i][j] = math.hypot(dx, dy)

        # Ma trận pheromone
        self.pheromone_matrix = [
            [1.0 for _ in range(self.num_cities)] for _ in range(self.num_cities)
        ]

        # Tạo đàn kiến
        self.ants = [Ant() for _ in range(self.num_ants)]

    # ============================================================
    #  CẬP NHẬT
    # ============================================================
    def update(self):
        # --- Giai đoạn 1: 5 con đầu tiên ---
        if self.generation == 0 and self.current_animating_index < self.animating_ants:
            self._animate_demo_ants()
            return

        # --- Giai đoạn 2: ACO thực tế ---
        self._run_aco_generation()

    # ============================================================
    #  GIAI ĐOẠN 1 - DEMO KIẾN
    # ============================================================
    def _animate_demo_ants(self):
        # Nếu đang chờ giữa 2 con
        if self.waiting_for_next_ant:
            self.ant_wait_counter += 1
            if self.ant_wait_counter >= self.ant_delay:
                self.waiting_for_next_ant = False
                self.ant_wait_counter = 0
            else:
                return

        ant = self.ants[self.current_animating_index]

        # Bắt đầu
        if len(ant.tour) == 0:
            start = random.randint(0, self.num_cities - 1)
            ant.tour.append(start)
            self.progress = 0.0
            if hasattr(self, "next_city"):
                del self.next_city
            return

        # Nếu còn thành phố để đi
        if len(ant.tour) < self.num_cities:
            current = ant.tour[-1]
            visited = set(ant.tour)

            # Chọn city kế
            if not hasattr(self, "next_city"):
                next_city = self._choose_next_city(current, visited)
                if next_city is None:
                    return
                self.next_city = next_city
                self.progress = 0.0

            # Tốc độ: chậm ở con đầu, nhanh dần ở con sau
            self.speed = 0.05 + 0.05 * self.current_animating_index
            self.progress += self.speed

            # Khi hoàn thành bước
            if self.progress >= 1.0:
                ant.tour.append(self.next_city)
                del self.next_city
                self.progress = 0.0

                # Nếu đi hết bản đồ
                if len(ant.tour) == self.num_cities:
                    self.demo_paths.append(ant.tour[:])
                    self.waiting_for_next_ant = True
                    self.ant_wait_counter = 0
                    self.current_animating_index += 1
            return

        # Nếu đi hết mà chưa được reset
        if len(ant.tour) == self.num_cities:
            self.demo_paths.append(ant.tour[:])
            self.current_animating_index += 1
            self.waiting_for_next_ant = True
            self.ant_wait_counter = 0

    # ============================================================
    #  GIAI ĐOẠN 2 - CHẠY ACO BÌNH THƯỜNG
    # ============================================================
    def _run_aco_generation(self):
        # Nếu đang chờ chuyển thế hệ
        if self.waiting_for_next_gen:
            self.generation_wait_counter += 1
            if self.generation_wait_counter >= self.generation_delay:
                self.waiting_for_next_gen = False
                self.generation_wait_counter = 0
                self.current_ant_index = 0
                self.generation += 1
            else:
                return

        # Nếu đang chờ giữa từng con
        if self.waiting_for_next_ant:
            self.ant_wait_counter += 1
            if self.ant_wait_counter >= self.ant_delay:
                self.waiting_for_next_ant = False
                self.ant_wait_counter = 0
            else:
                return

        # Cho từng con đi
        if self.current_ant_index < self.num_ants:
            self._let_one_ant_build_tour(self.current_ant_index)
            self.current_ant_index += 1
            self.waiting_for_next_ant = True
            self.ant_wait_counter = 0
        else:
            # Cập nhật pheromone sau khi xong 1 thế hệ
            self._update_pheromones()
            self.waiting_for_next_gen = True
            self.generation_wait_counter = 0

    # ============================================================
    #  CHỌN CITY TIẾP THEO
    # ============================================================
    def _choose_next_city(self, current, visited):
        choices, probs = [], []
        prob_sum = 0.0

        for j in range(self.num_cities):
            if j not in visited:
                tau = self.pheromone_matrix[current][j] ** self.alpha
                eta = (1.0 / (self.distance_matrix[current][j] + 1e-10)) ** self.beta
                prob_sum += tau * eta

        for j in range(self.num_cities):
            if j not in visited:
                tau = self.pheromone_matrix[current][j] ** self.alpha
                eta = (1.0 / (self.distance_matrix[current][j] + 1e-10)) ** self.beta
                prob = (tau * eta) / prob_sum if prob_sum > 0 else 0
                choices.append(j)
                probs.append(prob)

        return random.choices(choices, weights=probs, k=1)[0] if choices else None

    # ============================================================
    #  XÂY TOUR CHO MỘT CON KIẾN
    # ============================================================
    def _let_one_ant_build_tour(self, ant_index):
        ant = self.ants[ant_index]
        ant.clear()

        start = random.randint(0, self.num_cities - 1)
        ant.tour.append(start)

        while len(ant.tour) < self.num_cities:
            current = ant.tour[-1]
            next_city = self._choose_next_city(current, set(ant.tour))
            if next_city is None:
                break
            ant.tour.append(next_city)

        # Tính chiều dài
        length = sum(
            self.distance_matrix[ant.tour[i]][ant.tour[(i + 1) % self.num_cities]]
            for i in range(len(ant.tour))
        )
        ant.tour_length = length

        # Cập nhật best
        if length < self.best_tour_length:
            self.best_tour_length = length
            self.best_tour = ant.tour[:]
            self.new_best_tour_found = True

    # ============================================================
    #  CẬP NHẬT PHEROMONE
    # ============================================================
    def _update_pheromones(self):
        # Bay hơi
        for i in range(self.num_cities):
            for j in range(self.num_cities):
                self.pheromone_matrix[i][j] *= (1.0 - self.rho)

        # Cập nhật
        for ant in self.ants:
            if ant.tour_length > 0:
                delta = self.q / ant.tour_length
                for i in range(len(ant.tour)):
                    a = ant.tour[i]
                    b = ant.tour[(i + 1) % self.num_cities]
                    self.pheromone_matrix[a][b] += delta
                    self.pheromone_matrix[b][a] += delta
