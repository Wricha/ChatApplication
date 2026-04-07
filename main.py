from fastapi import FastAPI, Depends
from core.database import engine, Base
from routers import auth, chat, analytics
from models.user import User
from models.message import Message
from models.room import Room
from core.dependencies import RoleChecker, get_current_user
from schemas.user import TokenData
from sqladmin import Admin, ModelView
from services.admin_auth import authentication_backend

# Initialize Database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chat Application")

# Admin Configuration
class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username, User.role]
    can_create = True
    can_edit = True
    can_delete = True
    name = "User"
    name_plural = "Users"

class RoomAdmin(ModelView, model=Room):
    column_list = [Room.id, Room.name, Room.description]
    can_create = True
    can_edit = True
    can_delete = True
    name = "Room"
    name_plural = "Rooms"

class MessageAdmin(ModelView, model=Message):
    column_list = [Message.id, Message.room_id, Message.sender_id, Message.content, Message.timestamp]
    can_create = False  # Usually messages aren't manually created in admin
    can_edit = False
    can_delete = True
    name = "Message"
    name_plural = "Messages"

admin = Admin(app, engine, authentication_backend=authentication_backend)
admin.add_view(UserAdmin)
admin.add_view(RoomAdmin)
admin.add_view(MessageAdmin)

# Register Routers
app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(analytics.router)

# Sample Protected Routes for RBAC Demonstration
@app.get("/user-only", dependencies=[Depends(RoleChecker(["user", "admin"]))])
def user_route(current_user: TokenData = Depends(get_current_user)):
    return {"message": f"Hello {current_user.username}, you have user access!"}

@app.get("/admin-only", dependencies=[Depends(RoleChecker(["admin"]))])
def admin_route(current_user: TokenData = Depends(get_current_user)):
    return {"message": f"Hello {current_user.username}, you have admin access!"}

@app.get("/")
def read_root():
    return {"message": "Welcome to the Chat Application"}
