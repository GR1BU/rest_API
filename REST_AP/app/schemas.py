# app/schemas.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date

class ContactBase(BaseModel):
    first_name: str = Field(..., example="Ivan")
    last_name: str = Field(..., example="Ivanov")
    email: EmailStr
    phone: Optional[str] = None
    birthday: Optional[date] = None
    extra: Optional[str] = None

class ContactCreate(ContactBase):
    pass

class ContactUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    birthday: Optional[date] = None
    extra: Optional[str] = None

class ContactOut(ContactBase):
    id: int

    class Config:
        orm_mode = True
