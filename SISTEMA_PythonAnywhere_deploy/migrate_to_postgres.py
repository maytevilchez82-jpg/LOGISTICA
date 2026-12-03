from pathlib import Path

import psycopg
from werkzeug.security import generate_password_hash

from Modelo.excel_model import read_data


def migrate():
    import os

    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("Configura DATABASE_URL con la URL de PostgreSQL.")

    schema = Path(__file__).resolve().parent / "database" / "schema.sql"
    products, movements = read_data()

    with psycopg.connect(database_url) as connection:
        connection.execute(schema.read_text(encoding="utf-8"))

        with connection.transaction():
            admin_username = os.environ.get("ADMIN_USERNAME", "").strip()
            admin_password = os.environ.get("ADMIN_PASSWORD", "")
            visitor_usernames = [
                name.strip()
                for name in os.environ.get("VISITOR_USERNAMES", "").split(",")
                if name.strip()
            ]
            visitor_password = os.environ.get("VISITOR_PASSWORD", "")
            operaciones_password = os.environ.get("OPERACIONES_PASSWORD") or visitor_password

            if admin_username and admin_password:
                connection.execute(
                    """
                    INSERT INTO users (username, password_hash, role)
                    VALUES (%(username)s, %(password_hash)s, 'admin')
                    ON CONFLICT (username) DO UPDATE SET
                        password_hash = EXCLUDED.password_hash,
                        role = 'admin',
                        active = TRUE,
                        updated_at = NOW()
                    """,
                    {
                        "username": admin_username,
                        "password_hash": generate_password_hash(admin_password),
                    },
                )

            for username in visitor_usernames:
                password = (
                    operaciones_password
                    if username.casefold() == "operaciones"
                    else visitor_password
                )
                if not password:
                    continue
                connection.execute(
                    """
                    INSERT INTO users (username, password_hash, role)
                    VALUES (%(username)s, %(password_hash)s, 'visitor')
                    ON CONFLICT (username) DO UPDATE SET
                        password_hash = EXCLUDED.password_hash,
                        role = 'visitor',
                        active = TRUE,
                        updated_at = NOW()
                    """,
                    {
                        "username": username,
                        "password_hash": generate_password_hash(password),
                    },
                )

            for product in products:
                connection.execute(
                    """
                    INSERT INTO products (
                        id, sku, name, description, brand, model, part_number, project,
                        unit, inventory_group, category, floor, location, position,
                        section, observation, source_sheet, item, stock, min_stock,
                        price, updated_at
                    )
                    VALUES (
                        %(id)s, %(sku)s, %(name)s, %(description)s, %(brand)s,
                        %(model)s, %(part_number)s, %(project)s, %(unit)s,
                        %(inventory_group)s, %(category)s, %(floor)s, %(location)s,
                        %(position)s, %(section)s, %(observation)s, %(source_sheet)s,
                        %(item)s, %(stock)s, %(min_stock)s, %(price)s,
                        COALESCE(%(updated_at)s::timestamptz, NOW())
                    )
                    ON CONFLICT (id) DO UPDATE SET
                        sku = EXCLUDED.sku,
                        name = EXCLUDED.name,
                        description = EXCLUDED.description,
                        brand = EXCLUDED.brand,
                        model = EXCLUDED.model,
                        part_number = EXCLUDED.part_number,
                        project = EXCLUDED.project,
                        unit = EXCLUDED.unit,
                        inventory_group = EXCLUDED.inventory_group,
                        category = EXCLUDED.category,
                        floor = EXCLUDED.floor,
                        location = EXCLUDED.location,
                        position = EXCLUDED.position,
                        section = EXCLUDED.section,
                        observation = EXCLUDED.observation,
                        source_sheet = EXCLUDED.source_sheet,
                        item = EXCLUDED.item,
                        stock = EXCLUDED.stock,
                        min_stock = EXCLUDED.min_stock,
                        price = EXCLUDED.price,
                        updated_at = EXCLUDED.updated_at
                    """,
                    {
                        "id": int(product["id"]),
                        "sku": str(product.get("sku") or "").strip().upper(),
                        "name": str(product.get("name") or "").strip(),
                        "description": str(product.get("description") or product.get("name") or "").strip(),
                        "brand": str(product.get("brand") or "").strip(),
                        "model": str(product.get("model") or "").strip(),
                        "part_number": str(product.get("part_number") or "").strip(),
                        "project": str(product.get("project") or "").strip(),
                        "unit": str(product.get("unit") or "Unidades").strip(),
                        "inventory_group": str(product.get("group") or product.get("category") or "").strip(),
                        "category": str(product.get("category") or product.get("group") or "").strip(),
                        "floor": str(product.get("floor") or "").strip(),
                        "location": str(product.get("location") or "").strip(),
                        "position": str(product.get("position") or "").strip(),
                        "section": str(product.get("section") or "").strip(),
                        "observation": str(product.get("observation") or "").strip(),
                        "source_sheet": str(product.get("source_sheet") or "").strip(),
                        "item": str(product.get("item") or "").strip(),
                        "stock": int(product.get("stock") or 0),
                        "min_stock": int(product.get("min_stock") or 0),
                        "price": float(product.get("price") or 0),
                        "updated_at": product.get("updated_at"),
                    },
                )

            for movement in movements:
                connection.execute(
                    """
                    INSERT INTO movements (
                        id, product_id, movement_type, quantity, floor, location,
                        position, project, note, movement_group, created_at
                    )
                    VALUES (
                        %(id)s, %(product_id)s, %(movement_type)s, %(quantity)s,
                        %(floor)s, %(location)s, %(position)s, %(project)s,
                        %(note)s, %(movement_group)s,
                        COALESCE(%(created_at)s::timestamptz, NOW())
                    )
                    ON CONFLICT (id) DO UPDATE SET
                        product_id = EXCLUDED.product_id,
                        movement_type = EXCLUDED.movement_type,
                        quantity = EXCLUDED.quantity,
                        floor = EXCLUDED.floor,
                        location = EXCLUDED.location,
                        position = EXCLUDED.position,
                        project = EXCLUDED.project,
                        note = EXCLUDED.note,
                        movement_group = EXCLUDED.movement_group,
                        created_at = EXCLUDED.created_at
                    """,
                    {
                        "id": int(movement["id"]),
                        "product_id": int(movement["product_id"]),
                        "movement_type": str(movement["movement_type"]),
                        "quantity": int(movement["quantity"]),
                        "floor": str(movement.get("floor") or "").strip(),
                        "location": str(movement.get("location") or "").strip(),
                        "position": str(movement.get("position") or "").strip(),
                        "project": str(movement.get("project") or "").strip(),
                        "note": str(movement.get("note") or "").strip(),
                        "movement_group": str(movement.get("group") or "").strip(),
                        "created_at": movement.get("created_at"),
                    },
                )

            connection.execute(
                "SELECT setval(pg_get_serial_sequence('products', 'id'), COALESCE(MAX(id), 1), MAX(id) IS NOT NULL) FROM products"
            )
            connection.execute(
                "SELECT setval(pg_get_serial_sequence('movements', 'id'), COALESCE(MAX(id), 1), MAX(id) IS NOT NULL) FROM movements"
            )

    print(f"Migrados {len(products)} productos y {len(movements)} movimientos.")


if __name__ == "__main__":
    migrate()
