import json
import os
import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class Employee:
    """Сотрудник ателье"""
    id: int
    full_name: str
    position: str  # "швея", "главная_швея", "бухгалтер"
    phone: str
    hire_date: str
    is_active: bool = True


@dataclass
class Material:
    """Материал для пошива"""
    id: int
    name: str  # "хлопок", "шелк", "лен"
    material_type: str  # "ткань", "фурнитура", "нитки"
    quantity: float
    unit: str  # "метр", "штука"
    price_per_unit: float


@dataclass
class Order:
    """Заказ клиента"""
    id: int
    client_name: str
    phone: str
    product_type: str  # "платье", "рубашка", "брюки"
    measurements: str
    order_date: str
    deadline: str
    status: str  # "новый", "в_работе", "готово"
    assigned_employee_id: Optional[int] = None
    cost: float = 0.0


class LocalStorage:
    """Локальное хранилище данных"""

    def __init__(self, base_path: str = "data"):
        self.base_path = base_path
        self.create_directories()

    def create_directories(self):
        """Создание структуры папок для хранения данных"""
        directories = ['employees', 'materials', 'orders', 'reports']
        for directory in directories:
            os.makedirs(os.path.join(self.base_path, directory), exist_ok=True)

    def save_data(self, filename: str, data):
        """Сохранение данных в JSON файл"""
        filepath = os.path.join(self.base_path, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_data(self, filename: str):
        """Загрузка данных из JSON файла"""
        filepath = os.path.join(self.base_path, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def get_next_id(self, entity_type: str) -> int:
        """Генерация следующего ID для сущности"""
        files = {
            'employee': 'employees/employees.json',
            'material': 'materials/materials.json',
            'order': 'orders/orders.json'
        }
        data = self.load_data(files[entity_type])
        return max([item['id'] for item in data], default=0) + 1


class AtelierService:
    """Сервис управления ателье"""

    def __init__(self):
        self.storage = LocalStorage()
        self.employees = self.load_employees()
        self.materials = self.load_materials()
        self.orders = self.load_orders()

    def load_employees(self) -> List[Employee]:
        """Загрузка сотрудников из хранилища"""
        data = self.storage.load_data('employees/employees.json')
        return [Employee(**item) for item in data]

    def load_materials(self) -> List[Material]:
        """Загрузка материалов из хранилища"""
        data = self.storage.load_data('materials/materials.json')
        return [Material(**item) for item in data]

    def load_orders(self) -> List[Order]:
        """Загрузка заказов из хранилища"""
        data = self.storage.load_data('orders/orders.json')
        return [Order(**item) for item in data]

    def save_all_data(self):
        """Сохранение всех данных в хранилище"""
        self.storage.save_data('employees/employees.json', [asdict(e) for e in self.employees])
        self.storage.save_data('materials/materials.json', [asdict(m) for m in self.materials])
        self.storage.save_data('orders/orders.json', [asdict(o) for o in self.orders])

    def add_employee(self, full_name: str, position: str, phone: str) -> Employee:
        """Добавление нового сотрудника"""
        employee = Employee(
            id=self.storage.get_next_id('employee'),
            full_name=full_name,
            position=position,
            phone=phone,
            hire_date=datetime.datetime.now().strftime("%Y-%m-%d")
        )
        self.employees.append(employee)
        self.save_all_data()
        return employee

    def add_material(self, name: str, material_type: str, quantity: float, unit: str, price: float) -> Material:
        """Добавление нового материала"""
        material = Material(
            id=self.storage.get_next_id('material'),
            name=name,
            material_type=material_type,
            quantity=quantity,
            unit=unit,
            price_per_unit=price
        )
        self.materials.append(material)
        self.save_all_data()
        return material

    def create_order(self, client_name: str, phone: str, product_type: str, measurements: str, deadline: str) -> Order:
        """Создание нового заказа"""
        order = Order(
            id=self.storage.get_next_id('order'),
            client_name=client_name,
            phone=phone,
            product_type=product_type,
            measurements=measurements,
            order_date=datetime.datetime.now().strftime("%Y-%m-%d"),
            deadline=deadline,
            status="новый",
            cost=self.calculate_cost(product_type, measurements)
        )
        self.orders.append(order)
        self.save_all_data()
        return order

    def assign_order_to_employee(self, order_id: int, employee_id: int) -> bool:
        """Назначение заказа сотруднику"""
        order = next((o for o in self.orders if o.id == order_id), None)
        employee = next((e for e in self.employees if e.id == employee_id), None)

        if order and employee and employee.position in ['швея', 'главная_швея']:
            order.assigned_employee_id = employee_id
            order.status = "в_работе"
            self.save_all_data()
            return True
        return False

    def complete_order(self, order_id: int) -> bool:
        """Завершение заказа"""
        order = next((o for o in self.orders if o.id == order_id), None)
        if order and order.status == "в_работе":
            order.status = "готово"
            self.save_all_data()
            return True
        return False

    def calculate_cost(self, product_type: str, measurements: str) -> float:
        """Расчет стоимости заказа на основе типа изделия"""
        base_prices = {
            "платье": 3000,
            "рубашка": 1500,
            "брюки": 2000,
            "юбка": 1800,
            "пиджак": 4000
        }
        return base_prices.get(product_type, 2000)

    def get_available_seamstresses(self) -> List[Employee]:
        """Получение списка доступных швей"""
        return [e for e in self.employees if e.position in ['швея', 'главная_швея'] and e.is_active]

    def get_orders_by_status(self, status: str) -> List[Order]:
        """Получение заказов по статусу"""
        return [o for o in self.orders if o.status == status]

    def generate_daily_report(self) -> Dict:
        """Генерация ежедневного отчета"""
        report = {
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "total_employees": len(self.employees),
            "active_seamstresses": len(self.get_available_seamstresses()),
            "total_orders": len(self.orders),
            "new_orders": len(self.get_orders_by_status("новый")),
            "in_progress_orders": len(self.get_orders_by_status("в_работе")),
            "completed_orders": len(self.get_orders_by_status("готово")),
            "total_materials": len(self.materials)
        }

        # Сохранение отчета
        report_filename = f"reports/report_{report['date']}.json"
        self.storage.save_data(report_filename, report)

        return report


class AtelierCLI:
    """Консольный интерфейс для управления ателье"""

    def __init__(self):
        self.service = AtelierService()
        self.init_sample_data()

    def init_sample_data(self):
        """Инициализация тестовыми данными если хранилище пустое"""
        if not self.service.employees:
            print("Инициализация тестовыми данными...")
            self.service.add_employee("Иванова Мария Петровна", "главная_швея", "+7-900-123-45-67")
            self.service.add_employee("Петрова Анна Сергеевна", "швея", "+7-900-123-45-68")
            self.service.add_employee("Сидорова Екатерина Владимировна", "швея", "+7-900-123-45-69")
            self.service.add_employee("Кузнецова Ольга Ивановна", "бухгалтер", "+7-900-123-45-70")

            self.service.add_material("хлопок", "ткань", 100.5, "метр", 150.0)
            self.service.add_material("шелк", "ткань", 50.0, "метр", 300.0)
            self.service.add_material("лен", "ткань", 75.0, "метр", 200.0)
            self.service.add_material("пуговицы", "фурнитура", 500, "штука", 5.0)

            self.service.create_order("Смирнова А.В.", "+7-900-111-22-33", "платье", "рост=170, объем=88", "2025-09-30")
            self.service.create_order("Козлов П.С.", "+7-900-222-33-44", "рубашка", "размер=48, рост=175", "2025-09-28")

    def display_menu(self):
        """Отображение главного меню"""
        print("\n" + "=" * 50)
        print("       СИСТЕМА УПРАВЛЕНИЯ АТЕЛЬЕ «ХЛОПОК»")
        print("=" * 50)
        print("1. Просмотр сотрудников")
        print("2. Просмотр материалов")
        print("3. Просмотр заказов")
        print("4. Добавить сотрудника")
        print("5. Добавить материал")
        print("6. Создать заказ")
        print("7. Назначить заказ швее")
        print("8. Завершить заказ")
        print("9. Ежедневный отчет")
        print("0. Выход")
        print("=" * 50)

    def run(self):
        """Запуск консольного интерфейса"""
        while True:
            self.display_menu()
            choice = input("Выберите действие: ").strip()

            if choice == '1':
                self.show_employees()
            elif choice == '2':
                self.show_materials()
            elif choice == '3':
                self.show_orders()
            elif choice == '4':
                self.add_employee()
            elif choice == '5':
                self.add_material()
            elif choice == '6':
                self.create_order()
            elif choice == '7':
                self.assign_order()
            elif choice == '8':
                self.complete_order()
            elif choice == '9':
                self.generate_report()
            elif choice == '0':
                print("Выход из системы...")
                break
            else:
                print("Неверный выбор! Попробуйте снова.")

    def show_employees(self):
        """Показать список сотрудников"""
        print("\n--- СОТРУДНИКИ ---")
        for emp in self.service.employees:
            status = "активен" if emp.is_active else "неактивен"
            print(f"{emp.id}. {emp.full_name} ({emp.position}) - {emp.phone} - {status}")

    def show_materials(self):
        """Показать список материалов"""
        print("\n--- МАТЕРИАЛЫ ---")
        for mat in self.service.materials:
            print(f"{mat.id}. {mat.name} ({mat.material_type}) - {mat.quantity} {mat.unit} - {mat.price_per_unit} руб.")

    def show_orders(self):
        """Показать список заказов"""
        print("\n--- ЗАКАЗЫ ---")
        for order in self.service.orders:
            employee_info = "не назначен"
            if order.assigned_employee_id:
                emp = next((e for e in self.service.employees if e.id == order.assigned_employee_id), None)
                employee_info = emp.full_name if emp else "неизвестен"
            print(
                f"{order.id}. {order.product_type} для {order.client_name} - {order.status} - {order.cost} руб. - Исполнитель: {employee_info}")

    def add_employee(self):
        """Добавить нового сотрудника"""
        print("\n--- ДОБАВЛЕНИЕ СОТРУДНИКА ---")
        full_name = input("ФИО: ")
        position = input("Должность (швея/главная_швея/бухгалтер): ")
        phone = input("Телефон: ")

        employee = self.service.add_employee(full_name, position, phone)
        print(f"Сотрудник {employee.full_name} успешно добавлен!")

    def add_material(self):
        """Добавить новый материал"""
        print("\n--- ДОБАВЛЕНИЕ МАТЕРИАЛА ---")
        name = input("Название: ")
        material_type = input("Тип (ткань/фурнитура/нитки): ")
        quantity = float(input("Количество: "))
        unit = input("Единица измерения: ")
        price = float(input("Цена за единицу: "))

        material = self.service.add_material(name, material_type, quantity, unit, price)
        print(f"Материал {material.name} успешно добавлен!")

    def create_order(self):
        """Создать новый заказ"""
        print("\n--- СОЗДАНИЕ ЗАКАЗА ---")
        client_name = input("Имя клиента: ")
        phone = input("Телефон клиента: ")
        product_type = input("Тип изделия: ")
        measurements = input("Размеры: ")
        deadline = input("Срок выполнения (ГГГГ-ММ-ДД): ")

        order = self.service.create_order(client_name, phone, product_type, measurements, deadline)
        print(f"Заказ #{order.id} для {order.client_name} создан! Стоимость: {order.cost} руб.")

    def assign_order(self):
        """Назначить заказ швее"""
        print("\n--- НАЗНАЧЕНИЕ ЗАКАЗА ---")
        self.show_orders()
        order_id = int(input("ID заказа: "))

        seamstresses = self.service.get_available_seamstresses()
        print("Доступные швеи:")
        for emp in seamstresses:
            print(f"{emp.id}. {emp.full_name}")

        employee_id = int(input("ID швеи: "))

        if self.service.assign_order_to_employee(order_id, employee_id):
            print("Заказ успешно назначен!")
        else:
            print("Ошибка назначения заказа!")

    def complete_order(self):
        """Завершить заказ"""
        print("\n--- ЗАВЕРШЕНИЕ ЗАКАЗА ---")
        in_progress_orders = self.service.get_orders_by_status("в_работе")
        for order in in_progress_orders:
            print(f"{order.id}. {order.product_type} для {order.client_name}")

        order_id = int(input("ID завершаемого заказа: "))

        if self.service.complete_order(order_id):
            print("Заказ завершен!")
        else:
            print("Ошибка завершения заказа!")

    def generate_report(self):
        """Сгенерировать отчет"""
        report = self.service.generate_daily_report()
        print("\n--- ЕЖЕДНЕВНЫЙ ОТЧЕТ ---")
        for key, value in report.items():
            print(f"{key}: {value}")
        print(f"Отчет сохранен в data/reports/report_{report['date']}.json")


if __name__ == "__main__":
    # Создание и запуск системы
    cli = AtelierCLI()
    cli.run()