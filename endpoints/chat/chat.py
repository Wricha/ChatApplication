from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from models.message import Message
from models.user import User
from models.room import Room
from schemas.room import RoomCreate, RoomRead
from schemas.user import TokenData
from services.auth import decode_access_token
from services.websocket_manager import manager
from core.dependencies import RoleChecker, get_current_user
import json

chat_module = APIRouter(tags=["Chat"])

async def get_token_from_websocket(websocket: WebSocket):
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008)
        return None
    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=1008)
        return None
    return payload

@chat_module.post("/rooms", response_model=RoomRead)
def create_room(
    room_data: RoomCreate,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["user", "admin"]))
):
    db_room = db.query(Room).filter(Room.name == room_data.name).first()
    if db_room:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room name already exists"
        )
    new_room = Room(name=room_data.name, description=room_data.description)
    db.add(new_room)
    db.commit()
    db.refresh(new_room)
    return new_room

@chat_module.get("/rooms", response_model=List[RoomRead])
def list_rooms(
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    return db.query(Room).all()

@chat_module.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: int,
    db: Session = Depends(get_db)
):
    user_payload = await get_token_from_websocket(websocket)
    if not user_payload:
        return

    username = user_payload.get("sub")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        await websocket.close(code=1008)
        return

    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        await websocket.close(code=1008)
        return

    room_key = str(room_id)
    await manager.connect(websocket, room_key)

    try:
        recent_messages = db.query(Message)\
            .filter(Message.room_id == room_id)\
            .order_by(Message.id.desc())\
            .limit(50)\
            .all()

        history = [
            {
                "id": msg.id,
                "sender": msg.sender.username,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in reversed(recent_messages)
        ]
        await manager.send_personal_message({"type": "history", "messages": history}, websocket)

        await manager.broadcast_to_room(
            {"type": "info", "message": f"User {username} joined the room {room.name}"},
            room_key
        )

        while True:
            try:
                data = await websocket.receive_text()
            except Exception as e:
                print(f"Error receiving text: {e}")
                break

            try:
                message_data = json.loads(data)
                content = message_data.get("content")
            except json.JSONDecodeError:
                print(f"Received non-JSON data: {data}")
                continue

            if content:
                new_msg = Message(
                    room_id=room_id,
                    sender_id=user.id,
                    content=content
                )
                db.add(new_msg)
                db.commit()
                db.refresh(new_msg)
                print(f"Saved message ID {new_msg.id} to database.")

                await manager.broadcast_to_room(
                    {
                        "type": "message",
                        "id": new_msg.id,
                        "sender": username,
                        "content": content,
                        "timestamp": new_msg.timestamp.isoformat()
                    },
                    room_key
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket, room_key)
        await manager.broadcast_to_room(
            {"type": "info", "message": f"User {username} left the room"},
            room_key
        )
