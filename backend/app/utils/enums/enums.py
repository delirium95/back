from enum import Enum


class CompanyStatus(Enum):
    HIDDEN = "HIDDEN"
    VISIBLE = "VISIBLE"


class MembershipStatus(Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class MembershipRequest(Enum):
    REQUEST = "REQUEST"
    INVITE = "INVITE"


class UserRole(Enum):
    USER = "USER"
    ADMIN = "ADMIN"


class NotificationStatus(Enum):
    UNREAD = "UNREAD"
    READ = "READ"
