import csv
import io
from datetime import datetime
from typing import List, Optional, Union, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.message import Message
from models.room import Room
from models.user import User

class AnalyticsService:
    @staticmethod
    def get_messages_per_room(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        export: bool = False
    ) -> Union[List[Dict[str, Any]], str]:
        """
        Retrieves the count of messages sent in each room, with optional date filtering and CSV export.
        """
        query = db.query(Room.name, func.count(Message.id).label("message_count"))\
            .join(Message, Room.id == Message.room_id)\
            .group_by(Room.name)

        if start_date:
            query = query.filter(Message.timestamp >= start_date)
        if end_date:
            query = query.filter(Message.timestamp <= end_date)

        results = query.all()

        if export:
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(["Room Name", "Message Count"])
            for row in results:
                writer.writerow([row.name, row.message_count])
            return output.getvalue()

        return [{"room_name": r.name, "message_count": r.message_count} for r in results]

    @staticmethod
    def get_user_activity(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        export: bool = False
    ) -> Union[List[Dict[str, Any]], str]:
        """
        Tracks user participation based on messages sent, with optional date filtering and CSV export.
        """
        query = db.query(User.username, func.count(Message.id).label("messages_sent"))\
            .join(Message, User.id == Message.sender_id)\
            .group_by(User.username)

        if start_date:
            query = query.filter(Message.timestamp >= start_date)
        if end_date:
            query = query.filter(Message.timestamp <= end_date)

        results = query.all()

        if export:
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(["Username", "Messages Sent"])
            for row in results:
                writer.writerow([row.username, row.messages_sent])
            return output.getvalue()

        return [{"username": r.username, "messages_sent": r.messages_sent} for r in results]
