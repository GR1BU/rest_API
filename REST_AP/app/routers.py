# app/routers.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from . import crud, schemas
from .database import get_db

router = APIRouter(prefix="/api/contacts", tags=["contacts"])

@router.post("/", response_model=schemas.ContactOut, status_code=201)
def create_contact(contact: schemas.ContactCreate, db: Session = Depends(get_db)):
    # перевірка унікальності email
    existing = db.query(crud.models.Contact).filter(crud.models.Contact.email == contact.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_contact(db, contact)

@router.get("/", response_model=List[schemas.ContactOut])
def list_contacts(q: Optional[str] = Query(None, description="Query to search by name, lastname or email"),
                  upcoming: Optional[bool] = Query(False, description="If true, return contacts with birthdays in next 7 days"),
                  skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    if upcoming:
        results = crud.upcoming_birthdays(db, within_days=7)
        return results
    if q:
        return crud.search_contacts(db, q=q, skip=skip, limit=limit)
    return crud.get_contacts(db, skip=skip, limit=limit)

@router.get("/{contact_id}", response_model=schemas.ContactOut)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    c = crud.get_contact(db, contact_id)
    if not c:
        raise HTTPException(status_code=404, detail="Contact not found")
    return c

@router.put("/{contact_id}", response_model=schemas.ContactOut)
def replace_contact(contact_id: int, contact: schemas.ContactCreate, db: Session = Depends(get_db)):
    # повна заміна (PUT) — перевіряємо наявність
    existing = crud.get_contact(db, contact_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Contact not found")
    # перевірка унікальності email (якщо змінюється на уже зайнятий)
    other = db.query(crud.models.Contact).filter(crud.models.Contact.email == contact.email, crud.models.Contact.id != contact_id).first()
    if other:
        raise HTTPException(status_code=400, detail="Email already registered")
    # використовуємо update_contact (передамо всі поля)
    return crud.update_contact(db, contact_id, schemas.ContactUpdate(**contact.dict()))

@router.patch("/{contact_id}", response_model=schemas.ContactOut)
def update_contact(contact_id: int, contact: schemas.ContactUpdate, db: Session = Depends(get_db)):
    updated = crud.update_contact(db, contact_id, contact)
    if not updated:
        raise HTTPException(status_code=404, detail="Contact not found")
    return updated

@router.delete("/{contact_id}", status_code=204)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_contact(db, contact_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Contact not found")
    return None
