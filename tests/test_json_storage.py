import os
import json
from pathlib import Path
import pytest
from json_storage import load_products_dicts, load_products_from_json, save_products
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
    original = load_products_dicts(path)
    original_path = Path(path)
    temporary_path = original_path.with_name(original_path.name + ".tmp")
    other_products = [Product("Botella", 5, 20, "miscelanea")]
    def failing_dump(*args, **kwargs):
        raise OSError("Simulated write failure")
    monkeypatch.setattr(json, "dump", failing_dump )
    with pytest.raises(OSError):
        save_products(other_products, original_path)
    assert load_products_dicts(original_path) == original
    assert not temporary_path.exists()

def test_save_keeps_original_if_replace_fails(monkeypatch, saved_file):
    path, _ = saved_file
    original = load_products_dicts(path)
    original_path = Path(path)
    temporary_path = original_path.with_name(original_path.name + ".tmp")
    other_products = [Product("Botella", 5, 20, "miscelanea")]
    def failing_replace(*args, **kwargs):
        raise PermissionError("Simulated replace failure")
    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(PermissionError):
        save_products(other_products, original_path)
    assert load_products_dicts(original_path) == original
    assert not temporary_path.exists()


def test_load_product_dicts(saved_file):
    path, expected = saved_file
    content = load_products_dicts(path)

    assert content == expected


def test_load_products_keeps_data(saved_file):
    data = []
    path, expected = saved_file
    content = load_products_from_json(path)

    for product in content:
        data.append(product.to_dict())

    assert expected == data


def test_load_products_returns_products(saved_file):
    path, _ = saved_file
    content = load_products_from_json(path)

    for item in content:
        assert isinstance(item, Product)


def test_load_missing_file(path):
    with pytest.raises(FileNotFoundError):
        load_products_dicts(path)


def test_load_rejects_invalid_json(path):
    with open(path, "w", encoding="utf-8") as f:
        f.write("hola")

    with pytest.raises(json.JSONDecodeError):
        load_products_dicts(path)

@pytest.mark.parametrize("value", ["  raton  ", "Raton", "  RATON  "])
def test_load_rejects_duplicate_names(path, value):    
    product_list = [
        {"nombre": "Raton", "precio": 180, "stock": 5, "categoria": "tecnologia"},
        {"nombre": "raton", "precio": 100, "stock": 10, "categoria": "tecnologia"}
    ]
    product_list[0]["nombre"] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(product_list, f, ensure_ascii=False, indent=4)

    with pytest.raises(ValueError, match="Duplicate"):
        load_products_from_json(path)

            

        
        