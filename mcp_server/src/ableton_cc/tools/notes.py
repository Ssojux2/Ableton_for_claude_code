from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import BaseModel, ConfigDict, Field

from ._common import Beats, ClipPath, Pitch, call, tool

MAX_NOTES = 4096


class Note(BaseModel):
    """A MIDI note to add. Times in beats relative to the clip start."""

    model_config = ConfigDict(extra="forbid")

    pitch: int = Field(ge=0, le=127, description="MIDI pitch 0-127 (60 = C3)")
    start: float = Field(ge=0, description="Start in beats from the clip start")
    duration: float = Field(gt=0, description="Length in beats")
    velocity: float | None = Field(None, ge=1, le=127, description="1-127, default 100")
    mute: bool | None = None
    probability: float | None = Field(None, ge=0, le=1, description="0-1, default 1")
    velocity_deviation: float | None = Field(None, ge=-127, le=127, description="Random velocity range, default 0")
    release_velocity: float | None = Field(None, ge=0, le=127, description="Default 64")


class NoteMod(BaseModel):
    """Changes to an existing note, by id (from get_notes). Omitted fields stay as they are."""

    model_config = ConfigDict(extra="forbid")

    id: int = Field(ge=0, description="Note id from get_notes / add_notes")
    pitch: int | None = Field(None, ge=0, le=127)
    start: float | None = Field(None, ge=0)
    duration: float | None = Field(None, gt=0)
    velocity: float | None = Field(None, ge=1, le=127)
    mute: bool | None = None
    probability: float | None = Field(None, ge=0, le=1)
    velocity_deviation: float | None = Field(None, ge=-127, le=127)
    release_velocity: float | None = Field(None, ge=0, le=127)


NoteList = Annotated[list[Note], Field(min_length=1, max_length=MAX_NOTES)]
NoteModList = Annotated[list[NoteMod], Field(min_length=1, max_length=MAX_NOTES)]


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def get_notes(
        ctx: Context,
        clip: ClipPath,
        pitch_from: Pitch = 0,
        pitch_to: Pitch = 127,
        start: Beats | None = None,
        end: Beats | None = None,
        limit: Annotated[int, Field(ge=1)] = 2000,
    ) -> dict[str, Any]:
        """Read MIDI notes (with ids), sorted by start; defaults (mute false, probability 1, ...) are omitted.
        start/end in beats (give both to filter by time), pitch range 0-127.
        Read-only."""
        return call(ctx, "get_notes", locals())

    @tool(mcp)
    def add_notes(
        ctx: Context,
        clip: ClipPath,
        notes: NoteList,
        replace: Literal["none", "all", "range"] = "none",
    ) -> dict[str, Any]:
        """Add MIDI notes to a clip (max 4096). replace: all = clear the clip first, range = clear the notes' time/pitch span.
        pitch 0-127, start >= 0 and duration > 0 in beats, velocity 1-127 (default 100).
        Returns added ids and note_count. One request = one undo step; use `batch` to group."""
        return call(ctx, "add_notes", locals())

    @tool(mcp)
    def modify_notes(ctx: Context, clip: ClipPath, notes: NoteModList) -> dict[str, Any]:
        """Change existing notes by id; only the given fields change (transpose, move, resize, velocity...).
        Same units/ranges as add_notes.
        Returns the notes re-read after the change. One request = one undo step; use `batch` to group."""
        return call(ctx, "modify_notes", locals())

    @tool(mcp)
    def remove_notes(
        ctx: Context,
        clip: ClipPath,
        ids: list[int] | None = None,
        pitch_from: Pitch = 0,
        pitch_to: Pitch = 127,
        start: Beats | None = None,
        end: Beats | None = None,
    ) -> dict[str, Any]:
        """Remove notes by ids, or by time range (start and end required) within pitch_from..pitch_to.
        start/end in beats.
        Destructive (undoable with transport undo); never runs inside `batch`."""
        return call(ctx, "remove_notes", locals())
