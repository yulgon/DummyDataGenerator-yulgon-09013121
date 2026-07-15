# DummyDataGenerator PoC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an interactive, menu-driven console tool that generates N random `Sample`/`Order` records with realistic domain fields and appends them to `data/samples.json` / `data/orders.json`, using the same max+1 id scheme as `DataPersistence`'s `JsonRepository`.

**Architecture:** Three modules — `generator/repository.py` (`JsonStore`: append-only, `list_all`/`create`, max+1 id, no update/delete needed), `generator/factory.py` (pure random-data generators, no I/O), `generator/console.py` (`ConsoleView` I/O wrapper + `GeneratorConsole` menu loop tying the other two together). `main.py` wires it all together.

**Tech Stack:** Python 3, pytest (`tmp_path` for filesystem isolation), stdlib `json`/`os`/`random` only.

## Global Constraints

- Write-only / append-only — no update or delete operations anywhere in this tool.
- `JsonStore.create()` uses `max(existing ids, default=0) + 1` — identical scheme to `DataPersistence`'s `JsonRepository`, so generated data is structurally compatible with later stages.
- Order generation requires at least one existing sample; with zero samples, show a guidance message and do nothing (no exception, no partial writes).
- A non-numeric or non-positive count input shows "잘못된 입력입니다." and returns to the main menu without generating anything (no retry loop within the same prompt).
- Commit messages are written in English.
- Every task ends with its own commit.
- Tests use pytest's `tmp_path` fixture for `repository.py`/`console.py` (real file I/O, real `JsonStore`), and structural assertions (value ∈ pool / within range) for `factory.py`'s randomness — never assert an exact random value.
- This repo shares no code with `DataPersistence` or `DataMonitor`.

---

### Task 1: Project scaffolding + `repository.JsonStore`

**Files:**
- Create: `conftest.py` (repo root, empty)
- Create: `pytest.ini`
- Create: `generator/__init__.py` (empty)
- Create: `generator/repository.py`
- Test: `tests/test_repository.py`

**Interfaces:**
- Produces: `JsonStore(collection_name, base_dir="data")`
- Produces: `JsonStore.list_all() -> list[dict]`
- Produces: `JsonStore.create(data: dict) -> dict` (assigns `id` via max+1, persists, returns full record)

- [ ] **Step 1: Write the failing test**

Create `tests/test_repository.py`:

```python
from generator.repository import JsonStore


def test_create_assigns_sequential_id_and_returns_record(tmp_path):
    store = JsonStore("samples", base_dir=str(tmp_path))
    record = store.create({"name": "Sample A"})
    assert record["id"] == 1
    assert record["name"] == "Sample A"

    second = store.create({"name": "Sample B"})
    assert second["id"] == 2


def test_list_all_returns_all_records(tmp_path):
    store = JsonStore("samples", base_dir=str(tmp_path))
    store.create({"name": "Sample A"})
    store.create({"name": "Sample B"})
    assert store.list_all() == [
        {"id": 1, "name": "Sample A"},
        {"id": 2, "name": "Sample B"},
    ]


def test_list_all_returns_empty_list_when_no_file_exists(tmp_path):
    store = JsonStore("samples", base_dir=str(tmp_path))
    assert store.list_all() == []


def test_create_persists_across_store_instances(tmp_path):
    store1 = JsonStore("samples", base_dir=str(tmp_path))
    store1.create({"name": "Sample A"})

    store2 = JsonStore("samples", base_dir=str(tmp_path))
    assert store2.list_all() == [{"id": 1, "name": "Sample A"}]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_repository.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'generator'`

- [ ] **Step 3: Write the scaffolding and minimal implementation**

Create `conftest.py` (repo root) — empty file, zero bytes.

Create `pytest.ini`:

```ini
[pytest]
testpaths = tests
```

Create `generator/__init__.py` — empty file.

Create `generator/repository.py`:

```python
import json
import os


class JsonStore:
    def __init__(self, collection_name, base_dir="data"):
        self.base_dir = base_dir
        self.path = os.path.join(base_dir, f"{collection_name}.json")

    def _load(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, records):
        os.makedirs(self.base_dir, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    def list_all(self):
        return self._load()

    def create(self, data):
        records = self._load()
        next_id = max((r["id"] for r in records), default=0) + 1
        record = {"id": next_id, **data}
        records.append(record)
        self._save(records)
        return record
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_repository.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add conftest.py pytest.ini generator/ tests/test_repository.py
git commit -m "feat: add JsonStore with list_all() and create()"
```

---

### Task 2: `factory.make_sample()` and `factory.make_order()`

**Files:**
- Create: `generator/factory.py`
- Test: `tests/test_factory.py`

**Interfaces:**
- Produces: `SAMPLE_NAMES: list[str]`, `CUSTOMER_NAMES: list[str]` (module-level constants)
- Produces: `make_sample() -> dict` with keys `name`, `avg_production_time`, `yield_rate`, `stock`
- Produces: `make_order(sample_id) -> dict` with keys `sample_id`, `customer`, `qty`, `status`

- [ ] **Step 1: Write the failing test**

Create `tests/test_factory.py`:

```python
from generator.factory import make_sample, make_order, SAMPLE_NAMES, CUSTOMER_NAMES


def test_make_sample_returns_values_within_declared_ranges():
    sample = make_sample()
    assert sample["name"] in SAMPLE_NAMES
    assert 1.0 <= sample["avg_production_time"] <= 5.0
    assert 0.7 <= sample["yield_rate"] <= 1.0
    assert 0 <= sample["stock"] <= 100


def test_make_sample_returns_only_expected_keys():
    sample = make_sample()
    assert set(sample.keys()) == {"name", "avg_production_time", "yield_rate", "stock"}


def test_make_order_returns_values_within_declared_ranges():
    order = make_order(sample_id=1)
    assert order["sample_id"] == 1
    assert order["customer"] in CUSTOMER_NAMES
    assert 1 <= order["qty"] <= 20
    assert order["status"] == "RESERVED"


def test_make_order_returns_only_expected_keys():
    order = make_order(sample_id=1)
    assert set(order.keys()) == {"sample_id", "customer", "qty", "status"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_factory.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'generator.factory'`

- [ ] **Step 3: Write minimal implementation**

Create `generator/factory.py`:

```python
import random

SAMPLE_NAMES = ["Sample A", "Sample B", "Sample C", "Sample D", "Sample E"]
CUSTOMER_NAMES = ["Acme", "Globex", "Initech", "Umbrella", "Stark"]


def make_sample():
    return {
        "name": random.choice(SAMPLE_NAMES),
        "avg_production_time": round(random.uniform(1.0, 5.0), 1),
        "yield_rate": round(random.uniform(0.7, 1.0), 2),
        "stock": random.randint(0, 100),
    }


def make_order(sample_id):
    return {
        "sample_id": sample_id,
        "customer": random.choice(CUSTOMER_NAMES),
        "qty": random.randint(1, 20),
        "status": "RESERVED",
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_factory.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add generator/factory.py tests/test_factory.py
git commit -m "feat: add make_sample() and make_order() dummy data factories"
```

---

### Task 3: `ConsoleView` + `FakeView` test double

**Files:**
- Create: `generator/console.py` (with `ConsoleView` only — `GeneratorConsole` arrives in Task 4)
- Create: `tests/fakes.py`
- Test: `tests/test_console_view.py`

**Interfaces:**
- Produces: `ConsoleView.show_message(message: str) -> None`
- Produces: `ConsoleView.show_menu(title: str, options: list[tuple[int, str]]) -> None`
- Produces: `ConsoleView.get_input(prompt: str) -> str`
- Produces: `FakeView(inputs: list[str] = None)` with `.messages`, `.menus`, same method signatures as `ConsoleView`, `get_input` pops from `inputs` in order.

- [ ] **Step 1: Write the failing test**

Create `tests/test_console_view.py`:

```python
from generator.console import ConsoleView


def test_show_menu_prints_title_and_numbered_options(capsys):
    view = ConsoleView()
    view.show_menu("메인 메뉴", [(1, "시료 더미 생성"), (2, "주문 더미 생성"), (3, "종료")])
    captured = capsys.readouterr()
    assert "메인 메뉴" in captured.out
    assert "1. 시료 더미 생성" in captured.out
    assert "3. 종료" in captured.out


def test_show_message_prints_the_message(capsys):
    view = ConsoleView()
    view.show_message("hello")
    captured = capsys.readouterr()
    assert "hello" in captured.out
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_console_view.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'generator.console'`

- [ ] **Step 3: Write minimal implementation**

Create `generator/console.py`:

```python
class ConsoleView:
    def show_message(self, message):
        print(message)

    def show_menu(self, title, options):
        print(f"\n=== {title} ===")
        for number, label in options:
            print(f"{number}. {label}")

    def get_input(self, prompt):
        return input(prompt)
```

Create `tests/fakes.py`:

```python
class FakeView:
    """Test double for ConsoleView: feeds canned inputs, records shown output."""

    def __init__(self, inputs=None):
        self._inputs = list(inputs or [])
        self.messages = []
        self.menus = []

    def show_message(self, message):
        self.messages.append(message)

    def show_menu(self, title, options):
        self.menus.append((title, options))

    def get_input(self, prompt):
        return self._inputs.pop(0)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_console_view.py -v`
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add generator/console.py tests/fakes.py tests/test_console_view.py
git commit -m "feat: add ConsoleView and FakeView test double"
```

---

### Task 4: `GeneratorConsole` (sample and order generation menus)

**Files:**
- Modify: `generator/console.py` (add `GeneratorConsole`, importing from `generator.factory` and `generator.repository`)
- Test: `tests/test_generator_console.py`

**Interfaces:**
- Consumes: `FakeView` from `tests/fakes.py`; `JsonStore` from `generator/repository.py`; `make_sample`, `make_order` from `generator/factory.py`
- Produces: `GeneratorConsole(view, base_dir="data")` with `.run() -> None`

- [ ] **Step 1: Write the failing test**

Create `tests/test_generator_console.py`:

```python
from generator.console import GeneratorConsole
from generator.repository import JsonStore
from tests.fakes import FakeView


def test_generating_samples_creates_records_in_store(tmp_path):
    view = FakeView(inputs=["1", "2", "3"])  # generate samples, count=2, exit
    console = GeneratorConsole(view, base_dir=str(tmp_path))
    console.run()

    samples = JsonStore("samples", base_dir=str(tmp_path)).list_all()
    assert len(samples) == 2
    assert "시료 더미 2건 생성 완료." in view.messages


def test_generating_orders_without_samples_shows_guidance(tmp_path):
    view = FakeView(inputs=["2", "3"])  # generate orders directly (no samples yet), exit
    console = GeneratorConsole(view, base_dir=str(tmp_path))
    console.run()

    assert "먼저 시료를 생성하세요." in view.messages
    orders = JsonStore("orders", base_dir=str(tmp_path)).list_all()
    assert orders == []


def test_generating_orders_references_existing_sample_ids(tmp_path):
    # generate 2 samples, then 3 orders, then exit
    view = FakeView(inputs=["1", "2", "2", "3", "3"])
    console = GeneratorConsole(view, base_dir=str(tmp_path))
    console.run()

    sample_ids = {s["id"] for s in JsonStore("samples", base_dir=str(tmp_path)).list_all()}
    orders = JsonStore("orders", base_dir=str(tmp_path)).list_all()
    assert len(orders) == 3
    assert all(order["sample_id"] in sample_ids for order in orders)
    assert "주문 더미 3건 생성 완료." in view.messages


def test_non_numeric_count_shows_error_and_creates_nothing(tmp_path):
    view = FakeView(inputs=["1", "abc", "3"])
    console = GeneratorConsole(view, base_dir=str(tmp_path))
    console.run()

    assert "잘못된 입력입니다." in view.messages
    assert JsonStore("samples", base_dir=str(tmp_path)).list_all() == []


def test_zero_count_shows_error_and_creates_nothing(tmp_path):
    view = FakeView(inputs=["1", "0", "3"])
    console = GeneratorConsole(view, base_dir=str(tmp_path))
    console.run()

    assert "잘못된 입력입니다." in view.messages
    assert JsonStore("samples", base_dir=str(tmp_path)).list_all() == []


def test_invalid_menu_choice_shows_error(tmp_path):
    view = FakeView(inputs=["9", "3"])
    console = GeneratorConsole(view, base_dir=str(tmp_path))
    console.run()

    assert "잘못된 입력입니다." in view.messages
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_generator_console.py -v`
Expected: FAIL with `ImportError: cannot import name 'GeneratorConsole'`

- [ ] **Step 3: Write minimal implementation**

Add to `generator/console.py` (add `import random` and
`from generator.factory import make_sample, make_order` and
`from generator.repository import JsonStore` to the top, alongside the
existing `ConsoleView` class):

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_generator_console.py -v`
Expected: 6 passed

- [ ] **Step 5: Commit**

```bash
git add generator/console.py tests/test_generator_console.py
git commit -m "feat: add GeneratorConsole with sample and order generation menus"
```

---

### Task 5: `main.py` wiring + full test suite + manual smoke test

**Files:**
- Create: `main.py`
- Create: `.gitignore`

**Interfaces:**
- Consumes: `ConsoleView`, `GeneratorConsole` from `generator/console.py`
- Produces: `main()` entry point run via `if __name__ == "__main__"`

- [ ] **Step 1: Write main.py and .gitignore**

Create `main.py`:

```python
from generator.console import ConsoleView, GeneratorConsole


def main():
    view = ConsoleView()
    console = GeneratorConsole(view)
    console.run()


if __name__ == "__main__":
    main()
```

Create `.gitignore`:

```
__pycache__/
*.pyc
.pytest_cache/
data/
```

- [ ] **Step 2: Run the full automated test suite**

Run: `pytest -v`
Expected: all tests from Tasks 1-4 pass (16 passed)

- [ ] **Step 3: Manual smoke test — generate samples, then orders, then exit**

```bash
printf "1\n2\n2\n3\n3\n" | python main.py
```

(inputs: generate samples → count 2 → generate orders → count 3 → exit)

Expected: prints the main menu, "시료 더미 2건 생성 완료.", the menu again,
"주문 더미 3건 생성 완료.", then exits cleanly — no tracebacks. Confirm the
files were written correctly:

```bash
cat data/samples.json
cat data/orders.json
```

Expected: `data/samples.json` has 2 records with ids 1 and 2 and the
declared fields; `data/orders.json` has 3 records with ids 1-3, each
`sample_id` equal to either 1 or 2.

Clean up the throwaway data afterward (gitignored, but remove so the
working directory doesn't carry stray local state):

```bash
rm -rf data
```

- [ ] **Step 4: Commit**

```bash
git add main.py .gitignore
git commit -m "feat: wire up main.py entry point for DummyDataGenerator PoC"
```

## Self-Review Notes

- **Spec coverage:** sample generation, order generation (with the empty-samples guard and existing-id reference), count validation (non-numeric and non-positive), and invalid main-menu choice are each covered by a task and a test.
- **Placeholder scan:** no TBD/TODO; every step has complete, runnable code.
- **Type consistency:** `JsonStore(collection_name, base_dir="data")`'s constructor and `list_all`/`create` signatures are used identically in Tasks 1, 4, and 5. `GeneratorConsole(view, base_dir="data")`'s constructor and `FakeView`'s method names (`show_message`, `show_menu`, `get_input`) match `ConsoleView`'s exactly, established in Task 3 and relied on unchanged in Task 4.
