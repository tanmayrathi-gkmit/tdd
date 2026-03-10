from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from .database import get_db
from .models import Note, User
from .schemas import (
    NoteCreate,
    NoteUpdate,
    NoteResponse,
    UserCreate,
    UserUpdate,
    UserResponse,
)
from .utils import hash_password, send_verification_mail

auth_router = APIRouter(tags=["Auth"])
user_router = APIRouter(tags=["Users"])
note_router = APIRouter(tags=["Notes"])


@auth_router.post("/register")
async def user_registration(user: UserCreate, db: AsyncSession = Depends(get_db)):
    hashed_pwd = hash_password(user.password)
    db_user = User(username=user.username, email=user.email, hashed_password=hashed_pwd)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    await send_verification_mail(db_user.email)
    return {"message": "User registered, please verify your account, email sent"}


# --- User Endpoints ---


@user_router.post(
    "/users",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponse,
)
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    hashed_pwd = hash_password(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pwd,
        is_verified=True,
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


@user_router.get("/users", response_model=list[UserResponse])
async def read_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()


@user_router.get("/users/{user_id}", response_model=UserResponse)
async def read_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@user_router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int, user: UserUpdate, db: AsyncSession = Depends(get_db)
):
    db_user = await db.get(User, user_id)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    db_user.username = user.username
    db_user.email = user.email
    await db.commit()
    await db.refresh(db_user)
    return db_user


@user_router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    db_user = await db.get(User, user_id)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    await db.delete(db_user)
    await db.commit()
    return


# --- Note Endpoints ---


@note_router.post(
    "/notes/",
    status_code=status.HTTP_201_CREATED,
    response_model=NoteResponse,
)
async def create_note(note: NoteCreate, db: AsyncSession = Depends(get_db)):
    db_note = Note(**note.model_dump())
    db.add(db_note)
    # The IntegrityError happens when the user_id does not exist in the users table.
    # We should typically handle that or let the DB raise it, but in test_db we just commit.
    await db.commit()
    await db.refresh(db_note)
    return db_note


@note_router.get("/notes/", response_model=list[NoteResponse])
async def read_notes(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Note))
    return result.scalars().all()


@note_router.get("/notes/{note_id}", response_model=NoteResponse)
async def read_note(note_id: int, db: AsyncSession = Depends(get_db)):
    note = await db.get(Note, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    return note


@note_router.put("/notes/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: int, note: NoteUpdate, db: AsyncSession = Depends(get_db)
):
    db_note = await db.get(Note, note_id)
    if db_note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    db_note.title = note.title
    db_note.content = note.content
    await db.commit()
    await db.refresh(db_note)
    return db_note


@note_router.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(note_id: int, db: AsyncSession = Depends(get_db)):
    db_note = await db.get(Note, note_id)
    if db_note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    await db.delete(db_note)
    await db.commit()
    return
