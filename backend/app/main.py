from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import Note
from app.schemas import LoginRequest, LoginResponse, NoteCreate, NoteList, NoteRead
from app.services.summarizer import Summarizer


settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    username = payload.username.strip()
    if not username:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username is required")
    return LoginResponse(username=username, token=f"mock-token:{username}")


@app.post("/notes", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
async def create_note(payload: NoteCreate, db: Session = Depends(get_db)) -> Note:
    result = await Summarizer().summarize(payload.content)
    note = Note(
        owner=payload.owner.strip() or "demo",
        title=payload.title.strip() or "Untitled note",
        content=payload.content.strip(),
        summary=result.summary,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.post("/notes/upload", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
async def upload_note(
    owner: str = "demo",
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> Note:
    if not file.filename.lower().endswith(".txt"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only .txt files are supported")

    raw = await file.read()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File must be UTF-8 text") from exc

    if len(content.strip()) < 20:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Note must contain at least 20 characters")

    title = file.filename.rsplit(".", 1)[0].replace("_", " ").replace("-", " ").strip() or "Uploaded note"
    result = await Summarizer().summarize(content)
    note = Note(owner=owner.strip() or "demo", title=title, content=content.strip(), summary=result.summary)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/notes", response_model=NoteList)
def list_notes(owner: str = "demo", db: Session = Depends(get_db)) -> NoteList:
    stmt = select(Note).where(Note.owner == owner).order_by(Note.created_at.desc())
    return NoteList(notes=list(db.scalars(stmt)))


@app.get("/notes/search", response_model=NoteList)
def search_notes(q: str, owner: str = "demo", db: Session = Depends(get_db)) -> NoteList:
    query = f"%{q.strip()}%"
    stmt = (
        select(Note)
        .where(Note.owner == owner)
        .where(or_(Note.title.ilike(query), Note.content.ilike(query), Note.summary.ilike(query)))
        .order_by(Note.created_at.desc())
    )
    return NoteList(notes=list(db.scalars(stmt)))


@app.get("/notes/{note_id}", response_model=NoteRead)
def get_note(note_id: int, owner: str = "demo", db: Session = Depends(get_db)) -> Note:
    note = db.get(Note, note_id)
    if note is None or note.owner != owner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note

