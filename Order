# order_domain.py
# Creates and tracks an Order from the cart data.
#
# cart.py의 confirm_cart()가 반환하는 데이터 형식:
#   {
#     "items": {"Pocket Tissue": 2, "Lip Balm": 1},
#     "total_price": 17000
#   }
# 이 형식을 받아서 Order 객체로 변환합니다.

import uuid
from datetime import datetime
from enum import Enum

from payment_exceptions import OutOfStockError


class OrderStatus(Enum):
    PENDING = "PENDING"       # 결제 대기
    CONFIRMED = "CONFIRMED"   # 결제 완료
    CANCELLED = "CANCELLED"   # 취소


class Order:
    """
    cart.py의 confirm_cart() 결과를 받아 주문을 생성합니다.

    사용법:
        cart_data = shopping_cart.confirm_cart()
        order = Order(cart_data, product_db)
    """

    def __init__(self, cart_data: dict, product_db: dict):
        """
        Parameters:
            cart_data: confirm_cart()가 반환한 딕셔너리
                       {"items": {name: qty, ...}, "total_price": int}
            product_db: kiosk.py의 PRODUCTS 또는 cart.py의 product_db
                        {name: {"price": int, "stock": int}, ...}
        """
        self.order_id = str(uuid.uuid4())[:8].upper()
        self.items = cart_data["items"]         # {"Pocket Tissue": 2, ...}
        self.total_amount = cart_data["total_price"]
        self.product_db = product_db
        self.status = OrderStatus.PENDING
        self.created_at = datetime.now()

    def verify_stock(self):
        """모든 상품의 재고를 확인합니다. 재고 부족 시 OutOfStockError 발생."""
        for item_name, qty in self.items.items():
            stock = self.product_db.get(item_name, {}).get("stock", 0)
            if stock < qty:
                raise OutOfStockError(item_name)

    def confirm(self):
        self.status = OrderStatus.CONFIRMED

    def cancel(self):
        if self.status == OrderStatus.CONFIRMED:
            raise ValueError("이미 확정된 주문은 취소할 수 없습니다.")
        self.status = OrderStatus.CANCELLED

    def __repr__(self):
        return (f"Order(id={self.order_id}, "
                f"total={self.total_amount}원, "
                f"status={self.status.value})")
