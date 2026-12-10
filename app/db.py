from dataclasses import dataclass
import sqlite3
from datetime import datetime, timezone


@dataclass(frozen=True)
class Order:
    id: int
    user_id: int
    customer_name: str
    phone: str
    address: str
    volume_liters: int
    quantity: int
    status: str
    created_at: str


class OrderRepository:
    def __init__(self, path: str):
        self.path = path
        self._init_db()

    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_db(self):
        with self._connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("""CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL, phone TEXT NOT NULL, address TEXT NOT NULL,
                volume_liters INTEGER NOT NULL CHECK(volume_liters IN (5, 19)),
                quantity INTEGER NOT NULL CHECK(quantity BETWEEN 1 AND 100),
                status TEXT NOT NULL DEFAULT 'new', created_at TEXT NOT NULL)""")

    def create(self, *, user_id: int, customer_name: str, phone: str, address: str,
               volume_liters: int, quantity: int) -> Order:
        created = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            cursor = db.execute("""INSERT INTO orders
                (user_id, customer_name, phone, address, volume_liters, quantity, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id, customer_name, phone, address, volume_liters, quantity, created))
            row = db.execute("SELECT * FROM orders WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return Order(**dict(row))
