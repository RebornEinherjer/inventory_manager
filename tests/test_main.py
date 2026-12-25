import json

import pytest
from main import main


@pytest.fixture
def route(tmp_path):
    return tmp_path / "inventory.db"


def test_add_then_list_shows_product(route, capsys):
    # 1. Run "add", as if typed in the terminal
    code = main(["add", "Logitech Mouse", "180", "10", "Gamer", "--file", str(route)])

    # 2. Check the exit code and what was printed
    output = capsys.readouterr()
    assert code == 0
    assert "Added:" in output.out
    assert output.err == ""

    # 3. Run "list" on the same file
    code = main(["list", "--file", str(route)])

    output = capsys.readouterr()
    assert code == 0
    assert "Logitech Mouse" in output.out


def test_missing_file_is_an_error_and_is_not_created(capsys, route):
    code = main(["list", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 1
    assert "No inventory file found" in output.err
    assert not route.exists()


def test_duplicate_add(capsys, route):
    code = main(["add", "razer keyboard", "180", "5", "Gamer", "--file", str(route)])

    output = capsys.readouterr()
    assert code == 0
    assert "Added:" in output.out
    assert output.err == ""
    
    code = main(["add", "Razer Keyboard", "180", "5", "Gamer", "--file", str(route)])
    output=capsys.readouterr()
    assert code == 1
    assert "already exists" in output.err   


def test_search_missing_product(capsys, route):
    main(["add", "Mouse", "20", "2", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["search", "wooting keyboard", "--file", str(route)])
    output = capsys.readouterr()
    assert code == 1
    assert "not found" in output.err

def test_delete_cancelled_keeps_product(route, capsys, monkeypatch):
    # Setup: create a product with the CLI itself
    main(["add", "Logitech Mouse", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()                      # discard what "add" printed

    # Replace input: when delete asks, "the user" answers "n"
    monkeypatch.setattr("builtins.input", lambda prompt: "n")

    # Action
    code = main(["delete", "logitech mouse", "--file", str(route)])
    output = capsys.readouterr()

    # Checks
    assert code == 0
    assert "Cancelled." in output.out

    # The product must still be in the inventory
    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "Logitech Mouse" in output.out

def test_delete_product(route, capsys, monkeypatch):
    main(["add", "Logitech Mouse", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()                      

    monkeypatch.setattr("builtins.input", lambda prompt: "y")

    code = main(["delete", "logitech mouse", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "Deleted" in output.out

    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "Logitech Mouse" not in output.out


def test_delete_yes_skips_confirmation(route, capsys, monkeypatch):

    def input_cant_be_called(prompt):
        raise AssertionError("delete --yes should not ask for confirmation")

    main(["add", "Logitech Mouse", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()                      

    monkeypatch.setattr("builtins.input", input_cant_be_called)
    code = main(["delete","--yes", "logitech mouse", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "Deleted" in output.out

    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "Logitech Mouse" not in output.out

def test_stock_changes_are_saved(route, capsys):
    main(["add", "Logitech Mouse", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["stock", "logitech mouse", "2" ,"--file", str(route)])
    output = capsys.readouterr()
    assert code == 0
    assert "Updated:" in output.out

    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "stock: 12" in output.out

def test_stock_below_0_is_an_error(route, capsys):
    main(["add", "Logitech Mouse", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["stock", "logitech mouse", "-12" ,"--file", str(route)])
    output = capsys.readouterr()
    assert code == 1
    assert "cannot be lower than 0" in output.err

def test_total_value_has_2_decimals(capsys, route):
    main(["add", "Logitech Mouse", "180", "10", "Gamer", "--file", str(route)])
    main(["add", "Audeze Headphones", "300", "5", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["total-value", "--file", str(route)]) #3300
    output = capsys.readouterr()

    assert code == 0
    assert "3300.00" in output.out



# Safety net before v0.2: these tests only use the CLI, never the storage format

def test_low_stock_includes_exact_threshold(capsys, route):
    main(["add", "Mouse", "20", "2", "Gamer", "--file", str(route)])
    main(["add", "Keyboard", "50", "3", "Gamer", "--file", str(route)])
    main(["add", "Monitor", "200", "4", "Screens", "--file", str(route)])
    capsys.readouterr()

    code = main(["low-stock", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "Mouse" in output.out
    assert "Keyboard" in output.out
    assert "Monitor" not in output.out


def test_low_stock_uses_custom_threshold(capsys, route):
    main(["add", "Mouse", "20", "2", "Gamer", "--file", str(route)])
    main(["add", "Keyboard", "50", "3", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["low-stock", "--threshold", "2", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "Mouse" in output.out
    assert "Keyboard" not in output.out


def test_filter_shows_only_matching_category(capsys, route):
    main(["add", "Mouse", "20", "2", "Gamer", "--file", str(route)])
    main(["add", "Monitor", "200", "4", "Screens", "--file", str(route)])
    capsys.readouterr()

    code = main(["filter", " GAMER ", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "Mouse" in output.out
    assert "Monitor" not in output.out


def test_search_shows_only_the_product_found(capsys, route):
    main(["add", "Gaming Mouse", "20", "2", "Gamer", "--file", str(route)])
    main(["add", "Monitor", "200", "4", "Screens", "--file", str(route)])
    capsys.readouterr()

    code = main(["search", "gaming  MOUSE", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert output.out == "Gaming Mouse | Gamer | price: 20.00 | stock: 2\n"


@pytest.mark.parametrize("command", [
    ["stock", "Keyboard", "5"],
    ["delete", "Keyboard", "--yes"],
])
def test_changing_a_missing_product_is_an_error(capsys, route, command):
    main(["add", "Mouse", "20", "2", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main([*command, "--file", str(route)])
    output = capsys.readouterr()

    assert code == 1
    assert "not found" in output.err

def test_low_stock_empty_message_says_at_or_below(capsys, route):
    main(["add", "Monitor", "200", "4", "Screens", "--file", str(route)])
    capsys.readouterr()

    code = main(["low-stock", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "at or below" in output.out


def test_file_that_is_not_a_database_is_an_error(capsys, tmp_path):
    path = tmp_path / "inventario.json"
    path.write_text("[]", encoding="utf-8")

    code = main(["list", "--file", str(path)])
    output = capsys.readouterr()

    assert code == 1
    assert "Could not open" in output.err
    assert path.read_text(encoding="utf-8") == "[]"


def test_price_below_one_cent_is_an_error(capsys, route):
    code = main(["add", "Sticker", "0.001", "1", "Paper", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 1
    assert "at least 0.01" in output.err


def test_export_writes_products_to_json(capsys, route, tmp_path):
    main(["add", "Mouse", "19.99", "2", "Gamer", "--file", str(route)])
    path = tmp_path / "backup.json"

    code = main(["export", str(path), "--file", str(route)])

    assert code == 0
    assert "Exported 1 product(s)" in capsys.readouterr().out
    assert json.loads(path.read_text(encoding="utf-8")) == [
        {"nombre": "Mouse", "precio": 19.99, "stock": 2, "categoria": "Gamer"}
    ]


@pytest.mark.parametrize("answer, overwritten", [("n", False), ("y", True)])
def test_export_asks_before_overwriting(
    route, tmp_path, monkeypatch, answer, overwritten
):
    main(["add", "Mouse", "19.99", "2", "Gamer", "--file", str(route)])
    path = tmp_path / "backup.json"
    path.write_text("old data", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda prompt: answer)

    code = main(["export", str(path), "--file", str(route)])

    assert code == 0
    assert ("Mouse" in path.read_text(encoding="utf-8")) == overwritten


def test_export_yes_skips_confirmation(route, tmp_path):
    main(["add", "Mouse", "19.99", "2", "Gamer", "--file", str(route)])
    path = tmp_path / "backup.json"
    path.write_text("old data", encoding="utf-8")

    code = main(["export", str(path), "--yes", "--file", str(route)])

    assert code == 0
    assert "Mouse" in path.read_text(encoding="utf-8")


def test_export_never_replaces_the_database(capsys, route):
    main(["add", "Mouse", "19.99", "2", "Gamer", "--file", str(route)])

    code = main(["export", str(route), "--yes", "--file", str(route)])

    assert code == 1
    assert "Cannot export over" in capsys.readouterr().err
    assert main(["list", "--file", str(route)]) == 0


def write_json(path, items):
    path.write_text(json.dumps(items), encoding="utf-8")


def test_import_adds_products_to_a_new_database(capsys, route, tmp_path):
    path = tmp_path / "inventario.json"
    write_json(path, [
        {"nombre": "Mouse", "precio": 19.99, "stock": 2, "categoria": "Gamer"},
        {"nombre": "Pan", "precio": 10, "stock": 1, "categoria": "Kitchen"},
    ])

    code = main(["import", str(path), "--file", str(route)])
    assert code == 0
    assert "Imported 2 of 2" in capsys.readouterr().out

    main(["list", "--file", str(route)])
    assert capsys.readouterr().out == (
        "Mouse | Gamer | price: 19.99 | stock: 2\n"
        "Pan | Kitchen | price: 10.00 | stock: 1\n"
    )


def test_import_skips_invalid_items_and_keeps_the_rest(capsys, route, tmp_path):
    main(["add", "Mouse", "20", "5", "Gamer", "--file", str(route)])
    capsys.readouterr()
    path = tmp_path / "inventario.json"
    write_json(path, [
        {"nombre": " MOUSE ", "precio": 1, "stock": 1, "categoria": "Gamer"},
        {"nombre": "Lamp", "precio": -3, "stock": 1, "categoria": "Home"},
        "not a product",
        {"nombre": "Pan", "precio": 10, "stock": 1, "categoria": "Kitchen"},
    ])

    code = main(["import", str(path), "--file", str(route)])
    output = capsys.readouterr()

    assert code == 1
    assert "Skipped item 1: A product named 'Mouse' already exists" in output.err
    assert "Skipped item 2: Price must be greater than 0" in output.err
    assert "Skipped item 3" in output.err
    assert "Imported 1 of 4" in output.out

    main(["list", "--file", str(route)])
    assert capsys.readouterr().out == (
        "Mouse | Gamer | price: 20.00 | stock: 5\n"
        "Pan | Kitchen | price: 10.00 | stock: 1\n"
    )


def test_import_missing_json_does_not_create_the_database(capsys, route, tmp_path):
    code = main(["import", str(tmp_path / "nothing.json"), "--file", str(route)])

    assert code == 1
    assert "No JSON file found" in capsys.readouterr().err
    assert not route.exists()


@pytest.mark.parametrize("content", ["{broken", '{"nombre": "Mouse"}'])
def test_import_rejects_files_without_a_product_list(capsys, route, tmp_path, content):
    path = tmp_path / "inventario.json"
    path.write_text(content, encoding="utf-8")

    code = main(["import", str(path), "--file", str(route)])

    assert code == 1
    assert "Error:" in capsys.readouterr().err


def test_exported_file_can_be_imported_again(capsys, route, tmp_path):
    main(["add", "Café Machine", "19.99", "2", "Home  Pro", "--file", str(route)])
    backup = tmp_path / "backup.json"
    other = tmp_path / "other.db"
    main(["export", str(backup), "--file", str(route)])
    main(["import", str(backup), "--file", str(other)])
    capsys.readouterr()

    main(["list", "--file", str(other)])

    assert capsys.readouterr().out == "Café Machine | Home  Pro | price: 19.99 | stock: 2\n"


def test_trash_shows_deleted_products(capsys, route):
    main(["add", "Mouse", "20", "2", "Gamer", "--file", str(route)])
    main(["add", "Keyboard", "50", "3", "Gamer", "--file", str(route)])
    main(["delete", "Mouse", "--yes", "--file", str(route)])                                  
    capsys.readouterr()

    code = main(["trash", "--file", str(route)])
    output = capsys.readouterr()
    assert code == 0
    assert "Mouse" in output.out 
    assert "Keyboard" not in output.out 


def test_restore_brings_product_back(capsys, route):
    main(["add", "Mouse", "20", "2", "Gamer", "--file", str(route)])
    main(["delete", "Mouse", "--yes", "--file", str(route)])
    main(["restore", "Mouse", "--file", str(route)])
    capsys.readouterr()
    code = main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert code == 0
    assert "Mouse" in output.out

def test_restore_as_new_name(capsys, route):
    main(["add", "Mouse", "20", "5", "Gamer", "--file", str(route)])
    main(["delete", "Mouse", "--yes", "--file", str(route)])
    main(["add", "Mouse", "30", "1", "Gamer", "--file", str(route)])

    code = main(["restore", "mouse", "--file", str(route)])
    assert code == 1
    assert "already exists" in capsys.readouterr().err

    code = main(["restore", "mouse", "--as", "Old Mouse", "--file", str(route)])
    assert code == 0
    capsys.readouterr()

    main(["list", "--file", str(route)])
    assert capsys.readouterr().out == (
        "Old Mouse | Gamer | price: 20.00 | stock: 5\n"
        "Mouse | Gamer | price: 30.00 | stock: 1\n"
    )