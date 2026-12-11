from collections.abc import Sequence
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import EntryDep, SessionDep, require_api_key
from app.models import Entry
from app.schemas import EntryCreate, EntryRead, EntryUpdate, Stats
from app.stats import current_streak

router = APIRouter(
    prefix="/entries",
    tags=["entries"],
    dependencies=[Depends(require_api_key)],
)


async def commit_or_conflict(session: AsyncSession) -> None:
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "This source is already logged for that day"
        ) from exc


@router.get("", response_model=list[EntryRead])
async def list_entries(
    session: SessionDep,
    source: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Sequence[Entry]:
    query = select(Entry).order_by(Entry.read_on.desc(), Entry.id.desc())
    if source:
        query = query.where(Entry.source.contains(source, autoescape=True))
    result = await session.scalars(query.limit(limit).offset(offset))
    return result.all()


@router.post("", response_model=EntryRead, status_code=status.HTTP_201_CREATED)
async def create_entry(payload: EntryCreate, session: SessionDep) -> Entry:
    entry = Entry(**payload.model_dump())
    session.add(entry)
    await commit_or_conflict(session)
    return entry


# Must stay above "/{entry_id}", otherwise "stats" is parsed as an id.
@router.get("/stats")
async def read_stats(session: SessionDep) -> Stats:
    totals = await session.execute(
        select(func.count(Entry.id), func.coalesce(func.sum(Entry.minutes), 0))
    )
    sessions, total_minutes = totals.one()
    days = await session.scalars(select(Entry.read_on).distinct())
    return Stats(
        sessions=sessions,
        total_minutes=total_minutes,
        current_streak=current_streak(days, today=date.today()),
    )


@router.get("/{entry_id}", response_model=EntryRead)
async def read_entry(entry: EntryDep) -> Entry:
    return entry


@router.patch("/{entry_id}", response_model=EntryRead)
async def update_entry(
    payload: EntryUpdate, entry: EntryDep, session: SessionDep
) -> Entry:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entry, field, value)
    await commit_or_conflict(session)
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entry(entry: EntryDep, session: SessionDep) -> None:
    await session.delete(entry)
    await session.commit()
