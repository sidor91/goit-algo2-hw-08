import random
import time
from collections import OrderedDict


# Клас LRU-кешу на основі OrderedDict
class LRUCache:
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key: tuple) -> int:
        if key not in self.cache:
            return -1
        # Якщо ключ існує, переміщуємо його в кінець (робимо "найновішим")
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key: tuple, value: int) -> None:
        self.cache[key] = value
        self.cache.move_to_end(key)
        # Якщо перевищено ліміт, видаляємо найстаріший елемент (з початку)
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)


# Ініціалізація глобального кешу з ємністю 1000
lru_cache = LRUCache(1000)


# --- Функції БЕЗ кешування ---
def range_sum_no_cache(array, left, right):
    return sum(array[left : right + 1])


def update_no_cache(array, index, value):
    array[index] = value


# --- Функції з кешуванням ---
def range_sum_with_cache(array, left, right):
    key = (left, right)
    val = lru_cache.get(key)

    if val == -1:  # Cache miss
        val = sum(array[left : right + 1])
        lru_cache.put(key, val)

    return val


def update_with_cache(array, index, value):
    array[index] = value

    # Інвалідація діапазонів, що містять змінений індекс (лінійний прохід)
    keys_to_delete = [
        key for key in lru_cache.cache.keys() if key[0] <= index <= key[1]
    ]

    for key in keys_to_delete:
        del lru_cache.cache[key]


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% запитів — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # ~97% — Range
            if random.random() < p_hot:  # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:  # 5% — випадкові діапазони
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


def main():
    N = 100_000
    Q = 50_000

    # 1. Генерація масиву та запитів
    print("Генерація масиву та запитів...")
    original_array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(N, Q)

    # Робимо копії масиву, щоб обидва тести працювали з ідентичними даними
    array_for_no_cache = original_array.copy()
    array_for_cache = original_array.copy()

    # 2. Тестування БЕЗ кешу
    print("Виконання тестів без кешу...")
    start_time_no_cache = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(array_for_no_cache, query[1], query[2])
        elif query[0] == "Update":
            update_no_cache(array_for_no_cache, query[1], query[2])
    time_no_cache = time.perf_counter() - start_time_no_cache

    # 3. Тестування з кешем
    print("Виконання тестів з LRU-кешем...")
    start_time_with_cache = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(array_for_cache, query[1], query[2])
        elif query[0] == "Update":
            update_with_cache(array_for_cache, query[1], query[2])
    time_with_cache = time.perf_counter() - start_time_with_cache

    # 4. Виведення результатів
    print("\n--- Результати тестування ---")
    print(f"Без кешу : {time_no_cache:5.2f} c")

    # Запобігаємо діленню на нуль, якщо час виконання з кешем аномально швидкий
    if time_with_cache > 0:
        speedup = time_no_cache / time_with_cache
        print(f"LRU-кеш  : {time_with_cache:5.2f} c  (прискорення ×{speedup:.1f})")
    else:
        print(f"LRU-кеш  : {time_with_cache:5.2f} c  (прискорення неможливо обчислити)")


if __name__ == "__main__":
    main()
