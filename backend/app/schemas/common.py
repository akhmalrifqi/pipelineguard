from pydantic import BaseModel, ConfigDict


class APIModel(BaseModel):
    """Base schema with strict handling for unexpected fields."""

    model_config = ConfigDict(extra="forbid")
