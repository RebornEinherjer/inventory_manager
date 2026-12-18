# Gestor de Inventario — Plan v0.1 (publicar el 19-dic, margen el 20)

## Alcance v0.1
Validación en Producto.__init__, integridad (duplicados y guardado atómico),
eliminar_producto, consultas (bajo stock y valor total), test de integración,
CLI con argparse, README en inglés, CI, LICENSE y tag v0.1.0.

## Estado
- [x] Git, .gitignore, pytest.ini, repositorio en GitHub
- [x] normalizar_texto compartida (colapsa espacios); usada en buscar y filtrar
- [x] Rechazo de nombres duplicados al cargar y guardar
- [x] Validación en Producto.__init__
- [x] Guardado atómico (temporal + os.replace), con tests de fallo con monkeypatch
- [x] eliminar_producto
- [ ] productos_bajo_stock y valor_total_inventario
- [ ] Docstrings y contratos de gestion.py; mensajes de error con índice
- [ ] Test de integración: cargar, operar, guardar y recargar
- [ ] CLI con argparse y sus tests
- [ ] README (EN), GitHub Actions, LICENSE, tag v0.1.0, repositorio público
- [ ] Verificar clonando en una carpeta limpia

## Registro de decisiones
| Fecha | Decisión | Motivo |
|---|---|---|
| 16-dic | Validar en __init__ y en las fronteras; property a v0.2 | Evita nacer inválido sin reescribir los tests que mutan |
| 17-dic | normalizar_texto genérica en validaciones.py, colapsa espacios internos | Una sola definición de "mismo texto"; módulo base sin dependencias |
| 17-dic | Duplicados: ValueError, no se eliminan en silencio | No perder datos sin avisar |
| 17-dic | from_dict mantiene su validación | Solo ella detecta claves que faltan o sobran |
| 17-dic | Guardado atómico; si falla, se limpia el temporal y el error sube | La CLI decide qué mostrar |
| 17-dic | eliminar_producto: devuelve el eliminado, ValueError si no existe, elimina por identidad; confirmación en la CLI | Separar lógica e interfaz |
| 17-dic | productos_bajo_stock: umbral por defecto 3, <= | Decisión de negocio del autor |
| 17-dic | valor_total_inventario: sum sin redondear; la CLI formatea | float ya limita; Decimal en el Roadmap |
| 18-dic | Registro de movimientos fuera de v0.1 | Requiere modelo, formato y cálculo nuevos; varios días |

## Roadmap
### v0.2 — Modelo más robusto
- property con setters o dataclasses
- Precios con Decimal o en céntimos
- Evitar la doble validación en from_dict
- Tildes con unicodedata en normalizar_texto
- Excepción propia ProductoNoEncontrado
- Umbral mínimo de stock configurable por producto
- Fusión de stock al agregar un producto existente

### v0.3 — Movimientos
- Registro de compras y ventas (producto, cantidad, fecha)
- Punto de reorden calculado a partir del historial
- Migración del formato JSON

### Más adelante
- Temporales con nombre único (tempfile); copia de seguridad .bak
- Interfaz gráfica o web