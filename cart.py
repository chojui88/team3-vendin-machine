class ShoppingCart:
    def __init__(self, product_db):
        # 1번 팀원에게 받을 상품 데이터(메뉴판)
        self.product_db = product_db
        # 손님이 담을 장바구니 (초기에는 비어있음)
        self.cart = {}

    def add_item(self, item_name):
        """장바구니에 상품을 1개씩 추가하는 함수 (재고 확인 포함)"""
        
        # 1. 없는 상품인지 확인
        if item_name not in self.product_db:
            print(f"오류: '{item_name}'은(는) 메뉴에 없는 상품이야.")
            return False

        # 2. 현재 장바구니 수량 및 최대 재고량 확인
        current_quantity = self.cart.get(item_name, 0)
        max_stock = self.product_db[item_name]["stock"]

        # 3. 추가했을 때 재고를 초과하는지 검사
        if current_quantity + 1 > max_stock:
            print(f"알림: '{item_name}' 재고가 부족해. (최대 수량: {max_stock}개)")
            return False

        # 4. 장바구니에 1개 추가
        if item_name in self.cart:
            self.cart[item_name] += 1
        else:
            self.cart[item_name] = 1
            
        print(f"완료: {item_name} 1개 추가. (현재 {self.cart[item_name]}개)")
        return True

    def remove_item(self, item_name):
        """장바구니에서 상품을 1개씩 빼는 함수"""
        
        if item_name in self.cart:
            self.cart[item_name] -= 1
            print(f"완료: {item_name} 1개 삭제. (남은 수량: {self.cart[item_name]}개)")
            
            # 수량이 0이 되면 딕셔너리에서 아예 삭제
            if self.cart[item_name] == 0:
                del self.cart[item_name]
                print(f"알림: '{item_name}' 항목이 장바구니에서 제거됐어.")
            return True
        else:
            print(f"오류: '{item_name}'은(는) 장바구니에 없어.")
            return False

    def get_total_price(self):
        """장바구니 총액을 계산하는 함수"""
        
        total = 0
        for item, quantity in self.cart.items():
            price = self.product_db[item]["price"]
            total += price * quantity
        return total

    def clear_cart(self):
        """시간 초과 또는 수동으로 장바구니를 완전히 비우는 함수"""
        
        self.cart.clear()
        print("알림: 장바구니가 초기화됐어.")

    def confirm_cart(self):
        """결제 확정 시 3번 팀원에게 넘겨줄 데이터를 만들고 장바구니를 비우는 함수"""
        
        if not self.cart:
            print("오류: 장바구니가 비어 있어서 결제할 수 없어.")
            return None

        total_amount = self.get_total_price()
        
        # 3번 팀원과 약속한 규격대로 딕셔너리 포장
        final_data = {
            "items": self.cart.copy(),
            "total_price": total_amount
        }

        # 개발 및 테스트용 출력 (나중에 삭제 가능)
        print("\n[결제 진행] 3번 파트로 넘어갈 데이터:")
        print(final_data)

        # 다음 손님을 위해 결제 후 장바구니 비우기
        self.clear_cart()
        
        return final_data