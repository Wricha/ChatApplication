from pydantic import BaseModel, ConfigDict
from typing import Optional, List

class RoomBase(BaseModel):
    name: str
    description: Optional[str] = None

class RoomCreate(RoomBase):
    pass

class RoomRead(RoomBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
