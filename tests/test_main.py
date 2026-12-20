import pytest

from main import main


@pytest.fixture
def route(tmp_path):
    return tmp_path / "inventario.json"


def test_add_then_list_shows_product(route, capsys):
    # 1. Ejecutar "add", como si lo escribieras en la terminal
    code = main(["add", "Raton Logitech", "180", "10", "Gamer", "--file", str(route)])

    # 2. Comprobar el código de salida y lo que se imprimió
    salida = capsys.readouterr()
    assert code == 0
    assert "Added:" in salida.out
    assert salida.err == ""

    # 3. Ejecutar "list" sobre el mismo fichero
    code = main(["list", "--file", str(route)])

    salida = capsys.readouterr()
    assert code == 0
    assert "Raton Logitech" in salida.out


def test_list_receive_unexistent_file(capsys, route):
    code = main(["list", "--file", str(route)])
    output =capsys.readouterr()

    assert code == 0
    assert "Inventory is empty" in output.out
    assert "No inventory file found" in output.err

def test_duplicate_add(capsys, route):
    code = main(["add", "teclado razer", "180", "5", "Gamer", "--file", str(route)])

    output = capsys.readouterr()
    assert code == 0
    assert "Added:" in output.out
    assert output.err == ""
    
    code = main(["add", "Teclado Razer", "180", "5", "Gamer", "--file", str(route)])
    output=capsys.readouterr()
    assert code == 1
    assert "already exists" in output.err   


def test_search_unexistent_product(capsys, route):
    code = main(["search", "teclado wooting", "--file", str(route)])
    output = capsys.readouterr()
    assert code == 1
    assert "not found" in output.err

def test_delete_cancelled_keeps_product(route, capsys, monkeypatch):
    # Preparación: crear un producto con la propia CLI
    main(["add", "Raton Logitech", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()                      # vaciar lo que imprimió "add"

    # Sustituir input: cuando delete pregunte, "el usuario" responde "n"
    monkeypatch.setattr("builtins.input", lambda prompt: "n")

    # Acción
    code = main(["delete", "raton logitech", "--file", str(route)])
    output = capsys.readouterr()

    # Comprobaciones
    assert code == 0
    assert "Cancelled." in output.out

    # El producto debe seguir en el inventario
    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "Raton Logitech" in output.out

def test_delete_product(route, capsys, monkeypatch):
    main(["add", "Raton Logitech", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()                      

    monkeypatch.setattr("builtins.input", lambda prompt: "y")

    code = main(["delete", "raton logitech", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "Deleted" in output.out

    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "Raton Logitech" not in output.out


def test_delete_product_function_changed(route, capsys, monkeypatch):

    def input_cant_be_called(prompt):
        raise AssertionError("delete --yes should not ask for confirmation")

    main(["add", "Raton Logitech", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()                      

    monkeypatch.setattr("builtins.input", input_cant_be_called)
    code = main(["delete","--yes", "raton logitech", "--file", str(route)])
    output = capsys.readouterr()

    assert code == 0
    assert "Deleted" in output.out

    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "Raton Logitech" not in output.out

def test_stock_changes_are_saved(route, capsys):
    main(["add", "Raton Logitech", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["stock", "raton logitech", "2" ,"--file", str(route)])
    output = capsys.readouterr()
    assert code == 0
    assert "Updated:" in output.out

    main(["list", "--file", str(route)])
    output = capsys.readouterr()
    assert "stock: 12" in output.out

def test_below_0_doesnt_change_stock(route, capsys):
    main(["add", "Raton Logitech", "180", "10", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["stock", "raton logitech", "-12" ,"--file", str(route)])
    output = capsys.readouterr()
    assert code == 1
    assert "below 0" in output.err

def test_total_value_has_2_decimals(capsys, route):
    main(["add", "Raton Logitech", "180", "10", "Gamer", "--file", str(route)])
    main(["add", "Auriculares Audezee", "300", "5", "Gamer", "--file", str(route)])
    capsys.readouterr()

    code = main(["total-value", "--file", str(route)]) #3300
    output = capsys.readouterr()

    assert code == 0
    assert "3300.00" in output.out

