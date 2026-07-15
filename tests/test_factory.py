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
