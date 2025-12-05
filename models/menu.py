from pydantic import BaseModel 

class menuitems(BaseModel):
    name: str | None = None
    price: float | None = None
