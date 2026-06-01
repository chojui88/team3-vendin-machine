from dataclasses import dataclass

#데이터 구조 정의
@dataclass
class Product:

    id: int
    name: str
    price: int
    category: str
    image_path: str
    is_active: bool

    def to_dict(self) -> dict: #객체를 딕셔너리로 변환
        return{
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "category": self.category,
            "image_path": self.image_path,
            "is_active": self.is_active,
        }
    
    @staticmethod
    def from_dict(data: dict) -> "Product": #딕셔너리 -> 객체
         return Product(
            id=data["id"],
            name=data["name"],
            price=data["price"],
            category=data.get("category", "hygiene"), #get 키가 없어도 기본값을 쓰라는 뜻
            image_path=data.get("image_path", ""),
            is_active=bool(data.get("is_active", True)),
        )
