# from Backend.database.db_manager import DBManager
from Backend.models.product import Product

#cart - 상품 정보, 재고 정보
#order/payment - 결제후 재고 차감
#Admin - 재고 추가 ,상푸품 수정 (옵션)

class ProductService:
    #1. 상품 조회 (전체 상품 목록, 특정 상품 1개, 품절 상품 제외하고 가져괴)
    #2. 재고확인 (특정 상품 재고 수량 확인, 품절 여부)
    #3. 재고 감소 (장바구니에서 결제 완료)
    #4. 재고 추가 (관리자가 재고 보충)

    def __init__(self):
        self.products = [
            {"id": 1, "name": "Hand Sanitizer", "price": 2000, "stock": 10},
            {"id": 2, "name": "Wipes",          "price": 3000, "stock": 10},
            {"id": 3, "name": "Makeup Remover", "price": 5000, "stock": 10},
            {"id": 4, "name": "Lotion",         "price": 6000, "stock": 10},
            {"id": 5, "name": "Sunscreen",      "price": 6500, "stock": 10},
            {"id": 6, "name": "Tissue",         "price": 1000, "stock": 10},
            {"id": 7, "name": "Lip Balm",       "price": 3000, "stock": 10},
            {"id": 8, "name": "Scrunchies",     "price": 2000, "stock": 10},
            {"id": 9, "name": "Sanitary Pads",  "price": 2000, "stock": 10},
            {"id": 10,"name": "Deodorant",      "price": 6000, "stock": 10},
            {"id": 11,"name": "Toothbrush",     "price": 4000, "stock": 10},
            {"id": 12,"name": "Dental Floss",   "price": 1000, "stock": 10},
        ]

        

    #1. 상품조회
    def gall_products(self) -> list:
        #전체 상품
        return self.products


    def get_available_products(self) -> list:
        #재고 있는 상품만 반환(붐절 제외)
        return [
            product #개별상품
            for product in self.products
            if product["stock"] > 0
        ]
    

        

    #2. 재고 확인
    def get_stock(self, product_id: int) -> int:
        product = self._find(product_id)
        return product["stock"] if product else 0
        
        

    def is_available(self,product_id: int) -> bool:
        return self.get_stock(product_id) >0

        

    #3. 재고 차감(실제 주문 확정)
    def decrease_stock(self, product_id: int, quantity: int = 1) -> bool:
        product = self._find(product_id)
        if not product or product["stock"] < quantity:
            return False
        product["stock"] -= quantity
        return True
        #재고 충분하면 quantity 차감하고 True 반환
        

    #4. 재고 추가 (Admin용)
    def restock(self, product_id: int, quantity: int) -> None:
        product = self._find(product_id)
        if product:
            product["stock"] += quantity
   
   #내부 함수 find
    def _find(self, product_id: int) -> dict | None:
        for product in self.products:
            if product["id"] == product_id:
                return product
        
        return None


