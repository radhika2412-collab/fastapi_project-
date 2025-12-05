from fastapi import Depends,HTTPException
from controller.auth.user import get_current_user


def admin_required(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied! Admins only."
        )
    return current_user


