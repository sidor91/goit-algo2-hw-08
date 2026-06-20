import random
from typing import Dict
import time
from collections import deque


class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        # Словник для зберігання історії запитів кожного користувача
        self.user_history: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """Очищає застарілі запити з вікна користувача."""
        if user_id not in self.user_history:
            return

        history = self.user_history[user_id]

        # Видаляємо всі мітки часу, які вийшли за межі поточного вікна
        while history and current_time - history[0] > self.window_size:
            history.popleft()

        # Якщо після очищення історія порожня, видаляємо запис про користувача (Критерій 3)
        if not history:
            del self.user_history[user_id]

    def can_send_message(self, user_id: str) -> bool:
        """Перевіряє, чи може користувач відправити повідомлення."""
        current_time = time.time()
        self._cleanup_window(user_id, current_time)

        # Якщо історія запитів користувача менша за дозволений ліміт, повертаємо True
        return len(self.user_history.get(user_id, [])) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        """Записує нове повідомлення, якщо ліміт дозволяє."""
        current_time = time.time()
        self._cleanup_window(user_id, current_time)

        if len(self.user_history.get(user_id, [])) < self.max_requests:
            if user_id not in self.user_history:
                self.user_history[user_id] = deque()

            # Додаємо поточну мітку часу до історії
            self.user_history[user_id].append(current_time)
            return True

        return False

    def time_until_next_allowed(self, user_id: str) -> float:
        """Розраховує час очікування (у секундах) до можливості відправити повідомлення."""
        current_time = time.time()
        self._cleanup_window(user_id, current_time)

        if len(self.user_history.get(user_id, [])) < self.max_requests:
            return 0.0

        # Якщо ліміт вичерпано, час очікування залежить від найстарішого запиту у вікні
        oldest_request = self.user_history[user_id][0]
        wait_time = self.window_size - (current_time - oldest_request)

        return max(0.0, wait_time)


def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    # Симулюємо потік повідомлень від користувачів (послідовні ID від 1 до 20)
    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        # Симулюємо різних користувачів (ID від 1 до 5)
        user_id = message_id % 5 + 1

        # Оскільки record_message повертає bool, можемо одразу отримати результат
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(
            f"Повідомлення {message_id:2d} | Користувач {user_id} | "
            f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}"
        )

        # Невелика затримка між повідомленнями для реалістичності
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(
            f"Повідомлення {message_id:2d} | Користувач {user_id} | "
            f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}"
        )
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()
