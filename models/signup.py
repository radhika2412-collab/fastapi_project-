from pydantic import BaseModel


class SignupModel(BaseModel):
    name: str
    email: str
    password: str
    role: str = "user"   # user or admin

