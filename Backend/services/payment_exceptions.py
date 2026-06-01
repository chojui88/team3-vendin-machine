# payment_exceptions.py
# Custom errors for the payment and order domain.

class PaymentError(Exception):
    pass

class InsufficientFundsError(PaymentError):
    def __init__(self, required, available):
        self.required = required
        self.available = available
        super().__init__(f"카드 잔액 부족. 필요: {required}원, 보유: {available}원")

class InsufficientCashError(PaymentError):
    def __init__(self, required, inserted):
        self.required = required
        self.inserted = inserted
        super().__init__(f"현금 부족. 필요: {required}원, 투입: {inserted}원")

class OutOfStockError(PaymentError):
    def __init__(self, item_name):
        self.item_name = item_name
        super().__init__(f"재고 부족: {item_name}")

class OrderAlreadyProcessedError(PaymentError):
    def __init__(self, order_id):
        super().__init__(f"이미 처리된 주문: {order_id}")

class InvalidPaymentError(PaymentError):
    pass
