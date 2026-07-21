from pydantic import BaseModel


class HWND(BaseModel):
    value: int
    name: str
    class_name: str
