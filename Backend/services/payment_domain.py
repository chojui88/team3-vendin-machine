# payment_domain.py
# 카드/현금 결제 처리 및 주문 확정 로직.

from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum


from Backend.services.product_service import ProductService
from payment_exceptions import (
    InsufficientFundsError,
    InsufficientCashError,
    InvalidPaymentError,
    OrderAlreadyProcessedError,
)
from order_domain import Order, OrderStatus

manager = ProductService() 


class PaymentStatus(Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    DECLINED = "DECLINED"
    CANCELLED = "CANCELLED"


# ── 결제 추상 클래스 ──────────────────────────────────────────

class Payment(ABC):
    """카드/현금 공통 기반 클래스. process()와 cancel()은 반드시 구현해야 합니다."""

    def __init__(self, amount: int):
        if amount <= 0:
            raise InvalidPaymentError("결제 금액은 0보다 커야 합니다.")
        self.amount = amount
        self.status = PaymentStatus.PENDING

    @abstractmethod
    def process(self) -> bool:
        pass

    @abstractmethod
    def cancel(self):
        pass


# ── 카드 결제 ────────────────────────────────────────────────

class CardPayment(Payment):
    """
    카드 결제.

    사용법:
        payment = CardPayment(amount=order.total_amount, card_balance=50000)
        payment.process()
    """

    def __init__(self, amount: int, card_balance: int):
        super().__init__(amount)
        self.card_balance = card_balance

    def process(self) -> bool:
        if self.card_balance >= self.amount:
            self.card_balance -= self.amount
            self.status = PaymentStatus.APPROVED
            manager.decrease_stock(self.amount)
            return True
        self.status = PaymentStatus.DECLINED
        return False

    def cancel(self):
        if self.status == PaymentStatus.APPROVED:
            raise InvalidPaymentError("승인된 카드 결제는 취소할 수 없습니다.")
        self.status = PaymentStatus.CANCELLED


# ── 현금 결제 ────────────────────────────────────────────────

class CashPayment(Payment):
    """
    현금 결제. 거스름돈을 자동 계산합니다.

    사용법:
        payment = CashPayment(amount=order.total_amount, cash_inserted=10000)
        payment.process()
        print(payment.change_due)  # 거스름돈
    """

    def __init__(self, amount: int, cash_inserted: int):
        super().__init__(amount)
        self.cash_inserted = cash_inserted
        self.change_due = 0

    def process(self) -> bool:
        if self.cash_inserted >= self.amount:
            self.change_due = self.cash_inserted - self.amount
            self.status = PaymentStatus.APPROVED
            manager.decrease_stock(self.amount)
            return True
        self.status = PaymentStatus.DECLINED
        return False

    def cancel(self):
        if self.status == PaymentStatus.APPROVED:
            raise InvalidPaymentError("승인된 현금 결제는 취소할 수 없습니다.")
        self.status = PaymentStatus.CANCELLED


# ── 결제 검증 ────────────────────────────────────────────────

class PaymentValidator:
    """결제 실행 전 유효성 검사."""

    def validate(self, order: Order, payment: Payment):
        """모든 검사를 순서대로 실행. 실패 시 예외 발생."""
        # 1. 이미 처리된 주문인지 확인
        if order.status != OrderStatus.PENDING:
            raise OrderAlreadyProcessedError(order.order_id)

        # 2. 재고 확인
        order.verify_stock()

        # 3. 결제 수단별 잔액/현금 확인
        if isinstance(payment, CardPayment):
            if payment.card_balance < order.total_amount:
                raise InsufficientFundsError(order.total_amount, payment.card_balance)

        elif isinstance(payment, CashPayment):
            if payment.cash_inserted < order.total_amount:
                raise InsufficientCashError(order.total_amount, payment.cash_inserted)


# ── 결제 처리기 ──────────────────────────────────────────────

class PaymentProcessor:
    """
    결제 전체 흐름을 관리합니다.

    kiosk.py에서 사용하는 방법:
        processor = PaymentProcessor()

        # 카드 결제
        result = processor.process(order, CardPayment(order.total_amount, card_balance=50000))

        # 현금 결제
        result = processor.process(order, CashPayment(order.total_amount, cash_inserted=10000))

        if result["success"]:
            print(result["message"])
            print("거스름돈:", result["change"])
        else:
            print("실패:", result["message"])
    """

    def __init__(self):
        self.validator = PaymentValidator()

    def process(self, order: Order, payment: Payment) -> dict:
        """
        결제를 실행하고 결과를 딕셔너리로 반환합니다.

        Returns:
            {
                "success": bool,
                "message": str,
                "change": int,          # 현금 결제 시 거스름돈
                "order_id": str,
            }
        """
        try:
            self.validator.validate(order, payment)
            payment.process()
            order.confirm()

            change = payment.change_due if isinstance(payment, CashPayment) else 0
            msg = f"결제 완료. 주문번호: {order.order_id}"
            if change > 0:
                msg += f" | 거스름돈: {change}원"

            return {"success": True, "message": msg, "change": change, "order_id": order.order_id}

        except Exception as e:
            return {"success": False, "message": str(e), "change": 0, "order_id": order.order_id}

    def cancel(self, order: Order, payment: Payment) -> dict:
        """결제 취소."""
        try:
            payment.cancel()
            order.cancel()
            return {"success": True, "message": "결제가 취소되었습니다."}
        except Exception as e:
            return {"success": False, "message": str(e)}
