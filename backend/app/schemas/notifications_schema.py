import uuid

from pydantic import BaseModel, Field, ConfigDict


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID = Field()
    status: str = Field()
    message: str = Field()
    user_id: uuid.UUID = Field()


class ListNotificationsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    notifications: list[NotificationResponse] = Field([])
