class ShoppingCart:
    def __init__(self, product_service):
        # 1번 팀원의 ProductService 객체를 연결
        self.product_service = product_service
        # 장바구니 키값을 상품명(문자열)에서 상품 ID(정수)로 변경
        self.cart = {}

    def add_item(self, product_id):
        """장바구니에 상품을 1개씩 추가하는 함수 (ID 기준)"""
        
        # 1. 상품 존재 여부 및 정보 가져오기
        product = self.product_service._find(product_id)
        if not product:
            print(f"오류: ID {product_id}번은 메뉴에 없는 상품이야.")
            return False

        # 2. 현재 장바구니 수량 및 최대 재고량 확인
        current_quantity = self.cart.get(product_id, 0)
        max_stock = self.product_service.get_stock(product_id)

        # 3. 추가했을 때 재고를 초과하는지 검사
        if current_quantity + 1 > max_stock:
            print(f"알림: '{product['name']}' 재고가 부족해. (최대 수량: {max_stock}개)")
            return False

        # 4. 장바구니에 1개 추가
        if product_id in self.cart:
            self.cart[product_id] += 1
        else:
            self.cart[product_id] = 1
            
        print(f"완료: {product['name']} 1개 추가. (현재 {self.cart[product_id]}개)")
        return True

    def remove_item(self, product_id):
        """장바구니에서 상품을 1개씩 빼는 함수 (ID 기준)"""
        
        if product_id in self.cart:
            product = self.product_service._find(product_id)
            self.cart[product_id] -= 1
            print(f"완료: {product['name']} 1개 삭제. (남은 수량: {self.cart[product_id]}개)")
            
            # 수량이 0이 되면 딕셔너리에서 아예 삭제
            if self.cart[product_id] == 0:
                del self.cart[product_id]
                print(f"알림: '{product['name']}' 항목이 장바구니에서 제거됐어.")
            return True
        else:
            print(f"오류: ID {product_id}번 상품은 장바구니에 없어.")
            return False

    def get_total_price(self):
        """장바구니 총액을 계산하는 함수"""
        
        total = 0
        for product_id, quantity in self.cart.items():
            product = self.product_service._find(product_id)
            total += product["price"] * quantity
        return total

    def clear_cart(self):
        """장바구니를 완전히 비우는 함수"""
        
        self.cart.clear()
        print("알림: 장바구니가 초기화됐어.")

    def confirm_cart(self):
        """결제 확정 시 3번 팀원에게 넘겨줄 데이터를 만들고 장바구니를 비우는 함수"""
        
        if not self.cart:
            print("오류: 장바구니가 비어 있어서 결제할 수 없어.")
            return None

        total_amount = self.get_total_price()
        
        # 장바구니 확정 시 1번 팀원 코드의 재고 차감 함수 실행
        for product_id, qty in self.cart.items():
            self.product_service.decrease_stock(product_id, qty)
        
        # 3번 팀원에게 넘겨줄 데이터 (ID로 전달됨)
        final_data = {
            "items": self.cart.copy(),
            "total_price": total_amount
        }

        # 개발 및 테스트용 출력
        print("\n[결제 진행] 3번 파트로 넘어갈 데이터:")
        print(final_data)

        # 다음 손님을 위해 결제 후 장바구니 비우기
        self.clear_cart()
        
        return final_data
    
    def restore_cart_items(self, failed_items: dict):
        """결제 실패 시 깎였던 재고를 다시 원상복구하는 함수"""
        
        # 실패한 장바구니 데이터(final_data["items"])를 받아서 1번 팀원 창고에 다시 채워 넣음
        for product_id, qty in failed_items.items():
            self.product_service.restock(product_id, qty)
            
        print("알림: 결제 실패로 인해 장바구니 물품 재고가 모두 원상복구됐어.")