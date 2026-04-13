from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: str = "user"

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime

class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    stock: int
    image_url: str
    category: Optional[str] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    image_url: Optional[str] = None

class ProductResponse(BaseModel):
    id: int
    name: str
    description: str
    price: float
    stock: int
    image_url: str
    category: Optional[str]
    created_at: datetime

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    user_id: int
    items: List[OrderItemCreate]
    shipping_address: str
    payment_method: str

class OrderItemResponse(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    price_at_time: float

class OrderResponse(BaseModel):
    id: int
    user_id: int
    total: float
    status: str
    shipping_address: str
    created_at: datetime
    items: List[OrderItemResponse]