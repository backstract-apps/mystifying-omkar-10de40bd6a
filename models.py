from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Bookmarks(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    content_id = Column(Integer)
    note_text = Column(String, nullable=True)
    pinned = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Content(Base):
    __tablename__ = "content"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    body = Column(String, nullable=True)
    content_type = Column(String)
    exam_category = Column(String)
    subject = Column(String, nullable=True)
    chapter = Column(String, nullable=True)
    difficulty = Column(String, nullable=True)
    pyq_year = Column(Integer, nullable=True)
    frequency_in_exams = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DoubtSessions(Base):
    __tablename__ = "doubt_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    query_text = Column(String, nullable=True)
    query_image_url = Column(String, nullable=True)
    ai_response = Column(String, nullable=True)
    related_subject = Column(String, nullable=True)
    related_chapter = Column(String, nullable=True)
    related_content_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MockTestAttempts(Base):
    __tablename__ = "mock_test_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    content_id = Column(Integer)
    total_score = Column(Float, nullable=True)
    max_score = Column(Float, nullable=True)
    accuracy_percentage = Column(Float, nullable=True)
    time_taken_seconds = Column(Integer, nullable=True)
    biology_score = Column(Float, nullable=True)
    physics_score = Column(Float, nullable=True)
    chemistry_score = Column(Float, nullable=True)
    mathematics_score = Column(Float, nullable=True)
    rank_estimate = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationPreferences(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    streak_reminders = Column(Integer, nullable=True)
    mock_test_alerts = Column(Integer, nullable=True)
    new_content_alerts = Column(Integer, nullable=True)
    weekly_progress_summary = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    exam_goal = Column(String, nullable=True)
    target_year = Column(Integer, nullable=True)
    streak_count = Column(Integer)
    last_active_date = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    query_text = Column(String)
    exam_category_filter = Column(String, nullable=True)
    subject_filter = Column(String, nullable=True)
    content_type_filter = Column(String, nullable=True)
    results_count = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StreakHistory(Base):
    __tablename__ = "streak_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    activity_date = Column(String)
    minutes_studied = Column(Integer, nullable=True)
    content_items_accessed = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    content_id = Column(Integer)
    status = Column(String)
    score = Column(Float, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)
    bookmarked = Column(Integer)
    flagged_for_review = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


