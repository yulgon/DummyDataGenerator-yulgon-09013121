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
