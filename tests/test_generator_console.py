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
