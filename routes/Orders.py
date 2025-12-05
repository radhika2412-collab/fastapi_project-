from fastapi import FastAPI,Depends,HTTPException
from database.db_config import get_connection
from user_api import get_current_user
from pydantic import BaseModel
from controller.auth.user import get_current_user
from models.Orders import OrderModel  
app = FastAPI() 

@app.post("/order")
def place_order(order: OrderModel, current_user: dict = Depends(get_current_user)):
    return place_order(order, current_user)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)