import os
import json
from pathlib import Path
import pytest
from json_storage import load_json_items, save_products
from product import Product


@pytest.fixture
def path(tmp_path):
    return tmp_path / "productos.json"


@pytest.fixture
def product_list():
    return [
        Product("raton", 180, 5, "tecnologia"),
        Product("teclado", 100, 10, "tecnologia")
    ]


@pytest.fixture
def saved_file(path, product_list):
    data = []
    with open(path, "w", encoding="utf-8") as f:
        for item in product_list:
            data.append(item.to_dict())
        json.dump(data, f, ensure_ascii=False, indent=4)

    return path, data


def test_save_creates_file(path, product_list):
    save_products(product_list, path)

    with open(path, "r", encoding="utf-8") as f:
        content = json.load(f)

    assert content == [item.to_dict() for item in product_list]

def test_save_rejects_duplicate_names(path):
    data = [Product("raton", 180, 5, "tecnologia"), Product("  RatoN  ", 100, 10, "tecnologia")]
    with pytest.raises(ValueError, match="Duplicate"):
        save_products(data, path)
    assert not path.exists()


def test_save_keeps_original_if_write_fails(monkeypatch, saved_file):
    path, _ = saved_file
    original = load_json_items(path)
    original_path = Path(path)
    temporary_path = original_path.with_name(original_path.name + ".tmp")
    other_products = [Product("Botella", 5, 20, "miscelanea")]
    def failing_dump(*args, **kwargs):
        raise OSError("Simulated write failure")
    monkeypatch.setattr(json, "dump", failing_dump )
    with pytest.raises(OSError):
        save_products(other_products, original_path)
    assert load_json_items(original_path) == original
    assert not temporary_path.exists()

def test_save_keeps_original_if_replace_fails(monkeypatch, saved_file):
    path, _ = saved_file
    original = load_json_items(path)
    original_path = Path(path)
    temporary_path = original_path.with_name(original_path.name + ".tmp")
    other_products = [Product("Botella", 5, 20, "miscelanea")]
    def failing_replace(*args, **kwargs):
        raise PermissionError("Simulated replace failure")
    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(PermissionError):
        save_products(other_products, original_path)
    assert load_json_items(original_path) == original
    assert not temporary_path.exists()


def test_save_rejects_items_that_are_not_products(path):
    with pytest.raises(TypeError, match="index 1 is not a Product"):
        save_products([Product("raton", 180, 5, "tecnologia"), "teclado"], path)
    assert not path.exists()


def test_load_json_items_returns_the_list(saved_file):
    path, expected = saved_file

    assert load_json_items(path) == expected


def test_load_json_items_missing_file(path):
    with pytest.raises(FileNotFoundError):
        load_json_items(path)


def test_load_json_items_rejects_invalid_json(path):
    path.write_text("hola", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_json_items(path)


def test_load_json_items_rejects_other_types(path):
    path.write_text('{"nombre": "raton"}', encoding="utf-8")

    with pytest.raises(TypeError, match="must contain a list"):
        load_json_items(path)
