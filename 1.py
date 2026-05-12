from enum import Enum

# --- Enum: FuelType ---
class FuelType(Enum):
    DIESEL = "Diesel"
    PETROL = "Petrol"
    ELECTRIC = "Electric"

# --- Базовий клас Vehicle ---
class Vehicle:
    def __init__(self, brand, max_capacity, fuel_type, base_cost_per_km):
        self.brand = brand
        self.max_capacity = max_capacity
        self.fuel_type = fuel_type
        self.base_cost_per_km = base_cost_per_km
        self.current_load = 0.0

    def load_cargo(self, amount):
        if self.current_load + amount > self.max_capacity:
            print(f"  [Error] Неможливо завантажити {amount}т на {self.brand}. Перевищення ліміту!")
        else:
            self.current_load += amount

    def calculate_delivery_cost(self, distance):
        return distance * self.base_cost_per_km

# --- Нащадки: Truck та Van ---
class Truck(Vehicle):
    def calculate_delivery_cost(self, distance):
        # Вантажівки мають додатковий коефіцієнт за вагу
        load_factor = 1 + (self.current_load / self.max_capacity)
        return super().calculate_delivery_cost(distance) * load_factor

class Van(Vehicle):
    def calculate_delivery_cost(self, distance):
        # Фургони мають фіксований збір за обробку
        return super().calculate_delivery_cost(distance) + 50.0

# --- 1. ФУНКТОР (зі збереженням стану) ---
class DeliveryPricer:
    def __init__(self):
        self.total_calculated_sum = 0.0
        self.counter = 0

    def __call__(self, vehicle: Vehicle, distance: float):
        cost = vehicle.calculate_delivery_cost(distance)
        self.total_calculated_sum += cost
        self.counter += 1
        return cost

# --- 2. ОКРЕМИЙ КЛАС-ІТЕРАТОР (з фільтрацією завантаження > 50%) ---
class HeavyVehicleIterator:
    def __init__(self, vehicles):
        self._vehicles = vehicles
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self._index < len(self._vehicles):
            v = self._vehicles[self._index]
            self._index += 1
            if v.current_load > (v.max_capacity * 0.5):
                return v
        raise StopIteration

# --- 3. МЕНЕДЖЕР (Композиція та Генератор) ---
class FleetManager:
    def __init__(self):
        self._vehicles = []
        self.pricer = DeliveryPricer()  # Композиція функтора

    def add_vehicle(self, vehicle):
        self._vehicles.append(vehicle)

    def get_heavy_vehicles(self):
        return HeavyVehicleIterator(self._vehicles)

    def paginate_fleet(self, page_size):
        for i in range(0, len(self._vehicles), page_size):
            yield self._vehicles[i:i + page_size]

# --- 4. ДЕМОНСТРАЦІЯ РЕЗУЛЬТАТІВ ---
if __name__ == "__main__":
    manager = FleetManager()

    # Створюємо транспорт
    v1 = Truck("Volvo FH16", 20.0, FuelType.DIESEL, 1.5)
    v2 = Van("Mercedes Sprinter", 3.0, FuelType.PETROL, 1.0)
    v3 = Truck("Scania R500", 25.0, FuelType.DIESEL, 1.8)
    v4 = Van("Ford Transit", 3.5, FuelType.ELECTRIC, 0.8)
    v5 = Truck("MAN TGX", 18.0, FuelType.DIESEL, 1.4)

    # Завантажуємо деякі авто (для тесту ітератора)
    v1.load_cargo(15.0) # > 50%
    v2.load_cargo(0.5)  # < 50%
    v3.load_cargo(20.0) # > 50%
    v4.load_cargo(3.0)  # > 50%
    v5.load_cargo(2.0)  # < 50%

    manager.add_vehicle(v1); manager.add_vehicle(v2)
    manager.add_vehicle(v3); manager.add_vehicle(v4)
    manager.add_vehicle(v5)

    # --- Скріншот 1: Зміна стану функтора ---
    print("\n--- Демонстрація Функтора ---")
    distances = [100, 50, 200, 80, 120]
    for i, v in enumerate(manager._vehicles):
        cost = manager.pricer(v, distances[i])
        print(f"Вартість для {v.brand}: {cost:.1f}")

    print(f"\n[СТАН ФУНКТОРА]: Оброблено поїздок: {manager.pricer.counter}")
    print(f"[СТАН ФУНКТОРА]: Загальна сума: {manager.pricer.total_calculated_sum:.1f}")

    # --- Скріншот 2: Кастомний ітератор (фільтрація) ---
    print("\n--- Результат циклу for (HeavyVehicleIterator) ---")
    print("Транспорт із завантаженням > 50%:")
    for heavy_v in manager.get_heavy_vehicles():
        percent = (heavy_v.current_load / heavy_v.max_capacity) * 100
        print(f"-> {heavy_v.brand}: завантажено {heavy_v.current_load}т ({percent:.1f}%)")

    # --- Скріншот 3: Робота генератора (пагінація) ---
    print("\n--- Результат роботи генератора (пагінація по 2 об'єкти) ---")
    page_num = 1
    for page in manager.paginate_fleet(page_size=2):
        brands = [v.brand for v in page]
        print(f"Сторінка {page_num}: {brands}")
        page_num += 1