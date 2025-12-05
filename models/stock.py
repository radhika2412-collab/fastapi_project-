from pydantic import BaseModel


class StockItem(BaseModel):
    menu_id: int
    quantity: int