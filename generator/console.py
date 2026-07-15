import random

from generator.factory import make_sample, make_order
from generator.repository import JsonStore


class ConsoleView:
    def show_message(self, message):
        print(message)

    def show_menu(self, title, options):
        print(f"\n=== {title} ===")
        for number, label in options:
            print(f"{number}. {label}")

    def get_input(self, prompt):
        return input(prompt)


class GeneratorConsole:
    MENU_TITLE = "메인 메뉴"
    MENU_OPTIONS = [(1, "시료 더미 생성"), (2, "주문 더미 생성"), (3, "종료")]

    def __init__(self, view, base_dir="data"):
        self.view = view
        self.samples = JsonStore("samples", base_dir=base_dir)
        self.orders = JsonStore("orders", base_dir=base_dir)

    def run(self):
        while True:
            self.view.show_menu(self.MENU_TITLE, self.MENU_OPTIONS)
            choice = self.view.get_input("번호를 선택하세요: ")

            if choice == "1":
                self._generate_samples()
            elif choice == "2":
                self._generate_orders()
            elif choice == "3":
                return
            else:
                self.view.show_message("잘못된 입력입니다.")

    def _prompt_count(self):
        raw = self.view.get_input("생성할 개수를 입력하세요: ")
        try:
            count = int(raw)
        except ValueError:
            return None
        if count <= 0:
            return None
        return count

    def _generate_samples(self):
        count = self._prompt_count()
        if count is None:
            self.view.show_message("잘못된 입력입니다.")
            return
        for _ in range(count):
            self.samples.create(make_sample())
        self.view.show_message(f"시료 더미 {count}건 생성 완료.")

    def _generate_orders(self):
        existing_samples = self.samples.list_all()
        if not existing_samples:
            self.view.show_message("먼저 시료를 생성하세요.")
            return

        count = self._prompt_count()
        if count is None:
            self.view.show_message("잘못된 입력입니다.")
            return

        sample_ids = [s["id"] for s in existing_samples]
        for _ in range(count):
            sample_id = random.choice(sample_ids)
            self.orders.create(make_order(sample_id))
        self.view.show_message(f"주문 더미 {count}건 생성 완료.")
