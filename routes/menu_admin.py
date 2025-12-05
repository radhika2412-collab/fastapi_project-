from fastapi import FastAPI,HTTPException,Depends
from database.db_config import get_connection
from pydantic import BaseModel
from menu_api import add_menu
from user_api import get_current_user,admin_required

app = FastAPI()
@app.post("/menu")
def add_menu_item(item: BaseModel, current_user: dict = Depends(admin_required)):
    return add_menu(item, current_user)

@app.put("/menu/{item_id}")
def update_menu_item(item_id: int, item: BaseModel, current_user: dict = Depends(admin_required)):
    return update_menu_item(item_id, item, current_user)



@app.delete("/menu/{item_id}")
def delete_menu_item(item_id: int, current_user: dict = Depends(admin_required)):
    return delete_menu_item(item_id, current_user)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)