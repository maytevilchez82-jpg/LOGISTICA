CREATE TABLE IF NOT EXISTS products (
    id BIGSERIAL PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    brand TEXT NOT NULL DEFAULT '',
    model TEXT NOT NULL DEFAULT '',
    part_number TEXT NOT NULL DEFAULT '',
    project TEXT NOT NULL DEFAULT '',
    unit TEXT NOT NULL DEFAULT 'Unidades',
    inventory_group TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL DEFAULT '',
    floor TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    position TEXT NOT NULL DEFAULT '',
    section TEXT NOT NULL DEFAULT '',
    observation TEXT NOT NULL DEFAULT '',
    source_sheet TEXT NOT NULL DEFAULT '',
    item TEXT NOT NULL DEFAULT '',
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    min_stock INTEGER NOT NULL DEFAULT 0 CHECK (min_stock >= 0),
    price NUMERIC(15, 2) NOT NULL DEFAULT 0 CHECK (price >= 0),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS movements (
    id BIGSERIAL PRIMARY KEY,
    product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    movement_type TEXT NOT NULL CHECK (movement_type IN ('Entrada', 'Salida')),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    floor TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    position TEXT NOT NULL DEFAULT '',
    project TEXT NOT NULL DEFAULT '',
    note TEXT NOT NULL DEFAULT '',
    movement_group TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'visitor')),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_movements_product_id ON movements(product_id);
CREATE INDEX IF NOT EXISTS idx_movements_created_at ON movements(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);
