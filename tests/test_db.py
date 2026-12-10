from app.db import OrderRepository


def test_create_order_persists(tmp_path):
    repo = OrderRepository(str(tmp_path / "orders.db"))
    order = repo.create(user_id=42, customer_name="Анна", phone="+79991234567", address="ул. Ленина, 1", volume_liters=19, quantity=2)
    assert order.id == 1
    assert order.status == "new"
    reopened = OrderRepository(str(tmp_path / "orders.db"))
    assert reopened.create(user_id=43, customer_name="Иван", phone="89990000000", address="Дом 2", volume_liters=5, quantity=1).id == 2
