from pydantic import BaseModel

class OrderModel(BaseModel):
    menu_id: int
    quantity: int
