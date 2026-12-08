CREATE TABLE IF NOT EXISTS items (
    id   integer PRIMARY KEY,
    name text    NOT NULL,
    qty  integer NOT NULL
);
INSERT INTO items (id, name, qty)
SELECT g, 'item-' || g, 100 FROM generate_series(1, 100) AS g
ON CONFLICT DO NOTHING;