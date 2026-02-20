from pydantic import BaseModel


class CategoryResponse(BaseModel):
    id: int
    name: str
    sort_order: int = 0

    class Config:
        from_attributes = True


class CategoryCreate(BaseModel):
    name: str
    sort_order: int = 0


class ProductBase(BaseModel):
    name: str
    image_url: str | None = None
    price: float = 0.0
    category_id: int | None = None
    max_quantity: int | None = None


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    category_name: str | None = None

    class Config:
        from_attributes = True


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = 1


class OrderCreate(BaseModel):
    customer_name: str
    team: str
    phone: str
    items: list[OrderItemCreate]
    comment: str | None = None


class OrderItemResponse(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    price: float

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    customer_name: str
    team: str
    phone: str
    items: list[OrderItemResponse]
    comment: str | None = None

    class Config:
        from_attributes = True


class LandingSettingsUpdate(BaseModel):
    desktop_image: str | None = None
    mobile_image: str | None = None
