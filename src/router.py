from fastapi import APIRouter, Depends, HTTPException, status
from .database import get_db
from .models import Note
from sqlalchemy.ext.asyncio import AsyncSession
from .schemas import NoteCreate, NoteUpdate, NoteResponse

router = APIRouter()


@router.post(
    "/notes/", status_code=status.HTTP_201_CREATED, response_model=NoteResponse
)
async def create_note(note: NoteCreate, db: AsyncSession = Depends(get_db)):
    db_note = Note(**note.model_dump())
    db.add(db_note)
    await db.commit()
    await db.refresh(db_note)
    return db_note


@router.get("/notes/", response_model=list[NoteResponse])
async def read_notes(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select

    result = await db.execute(select(Note))
    return result.scalars().all()


@router.get("/notes/{note_id}", response_model=NoteResponse)
async def read_note(note_id: int, db: AsyncSession = Depends(get_db)):
    note = await db.get(Note, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    return note


@router.put("/notes/{note_id}", response_model=NoteResponse)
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


@router.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(note_id: int, db: AsyncSession = Depends(get_db)):
    db_note = await db.get(Note, note_id)
    if db_note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    await db.delete(db_note)
    await db.commit()
    return
