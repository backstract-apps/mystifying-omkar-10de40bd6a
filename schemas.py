from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Bookmarks(BaseModel):
    user_id: int
    content_id: int
    note_text: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadBookmarks(BaseModel):
    user_id: int
    content_id: int
    note_text: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Content(BaseModel):
    title: str
    body: Optional[str]=None
    content_type: str
    exam_category: str
    subject: Optional[str]=None
    chapter: Optional[str]=None
    difficulty: Optional[str]=None
    pyq_year: Optional[Union[int, float]]=None
    frequency_in_exams: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadContent(BaseModel):
    title: str
    body: Optional[str]=None
    content_type: str
    exam_category: str
    subject: Optional[str]=None
    chapter: Optional[str]=None
    difficulty: Optional[str]=None
    pyq_year: Optional[Union[int, float]]=None
    frequency_in_exams: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DoubtSessions(BaseModel):
    user_id: int
    query_text: Optional[str]=None
    query_image_url: Optional[str]=None
    ai_response: Optional[str]=None
    related_subject: Optional[str]=None
    related_chapter: Optional[str]=None
    related_content_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDoubtSessions(BaseModel):
    user_id: int
    query_text: Optional[str]=None
    query_image_url: Optional[str]=None
    ai_response: Optional[str]=None
    related_subject: Optional[str]=None
    related_chapter: Optional[str]=None
    related_content_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MockTestAttempts(BaseModel):
    user_id: int
    content_id: int
    total_score: Optional[float]=None
    max_score: Optional[float]=None
    accuracy_percentage: Optional[float]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    biology_score: Optional[float]=None
    physics_score: Optional[float]=None
    chemistry_score: Optional[float]=None
    mathematics_score: Optional[float]=None
    rank_estimate: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None


class ReadMockTestAttempts(BaseModel):
    user_id: int
    content_id: int
    total_score: Optional[float]=None
    max_score: Optional[float]=None
    accuracy_percentage: Optional[float]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    biology_score: Optional[float]=None
    physics_score: Optional[float]=None
    chemistry_score: Optional[float]=None
    mathematics_score: Optional[float]=None
    rank_estimate: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    user_id: int
    streak_reminders: Optional[Union[int, float]]=None
    mock_test_alerts: Optional[Union[int, float]]=None
    new_content_alerts: Optional[Union[int, float]]=None
    weekly_progress_summary: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    user_id: int
    streak_reminders: Optional[Union[int, float]]=None
    mock_test_alerts: Optional[Union[int, float]]=None
    new_content_alerts: Optional[Union[int, float]]=None
    weekly_progress_summary: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    exam_goal: Optional[str]=None
    target_year: Optional[Union[int, float]]=None
    streak_count: int
    last_active_date: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    exam_goal: Optional[str]=None
    target_year: Optional[Union[int, float]]=None
    streak_count: int
    last_active_date: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SearchHistory(BaseModel):
    user_id: int
    query_text: str
    exam_category_filter: Optional[str]=None
    subject_filter: Optional[str]=None
    content_type_filter: Optional[str]=None
    results_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSearchHistory(BaseModel):
    user_id: int
    query_text: str
    exam_category_filter: Optional[str]=None
    subject_filter: Optional[str]=None
    content_type_filter: Optional[str]=None
    results_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StreakHistory(BaseModel):
    user_id: int
    activity_date: str
    minutes_studied: Optional[Union[int, float]]=None
    content_items_accessed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStreakHistory(BaseModel):
    user_id: int
    activity_date: str
    minutes_studied: Optional[Union[int, float]]=None
    content_items_accessed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProgress(BaseModel):
    user_id: int
    content_id: int
    status: str
    score: Optional[float]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    bookmarked: int
    flagged_for_review: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProgress(BaseModel):
    user_id: int
    content_id: int
    status: str
    score: Optional[float]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    bookmarked: int
    flagged_for_review: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostStreakHistory(BaseModel):
    user_id: int = Field(...)
    activity_date: str = Field(..., max_length=100)
    minutes_studied: Optional[int]=None
    content_items_accessed: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMockTestAttempts(BaseModel):
    user_id: int = Field(...)
    content_id: int = Field(...)
    total_score: Optional[Any]=None
    max_score: Optional[Any]=None
    accuracy_percentage: Optional[Any]=None
    time_taken_seconds: Optional[int]=None
    biology_score: Optional[Any]=None
    physics_score: Optional[Any]=None
    chemistry_score: Optional[Any]=None
    mathematics_score: Optional[Any]=None
    rank_estimate: Optional[int]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMockTestAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    content_id: int = Field(...)
    total_score: Optional[Any]=None
    max_score: Optional[Any]=None
    accuracy_percentage: Optional[Any]=None
    time_taken_seconds: Optional[int]=None
    biology_score: Optional[Any]=None
    physics_score: Optional[Any]=None
    chemistry_score: Optional[Any]=None
    mathematics_score: Optional[Any]=None
    rank_estimate: Optional[int]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStreakHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    activity_date: str = Field(..., max_length=100)
    minutes_studied: Optional[Union[int, float]]=None
    content_items_accessed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProgress(BaseModel):
    user_id: Union[int, float] = Field(...)
    content_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    score: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    bookmarked: Union[int, float] = Field(...)
    flagged_for_review: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    content_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    score: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    bookmarked: Union[int, float] = Field(...)
    flagged_for_review: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    streak_reminders: Optional[Union[int, float]]=None
    mock_test_alerts: Optional[Union[int, float]]=None
    new_content_alerts: Optional[Union[int, float]]=None
    weekly_progress_summary: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    streak_reminders: Optional[Union[int, float]]=None
    mock_test_alerts: Optional[Union[int, float]]=None
    new_content_alerts: Optional[Union[int, float]]=None
    weekly_progress_summary: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDoubtSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    query_text: Optional[str]=None
    query_image_url: Optional[str]=None
    ai_response: Optional[str]=None
    related_subject: Optional[str]=None
    related_chapter: Optional[str]=None
    related_content_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDoubtSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    query_text: Optional[str]=None
    query_image_url: Optional[str]=None
    ai_response: Optional[str]=None
    related_subject: Optional[str]=None
    related_chapter: Optional[str]=None
    related_content_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSearchHistory(BaseModel):
    user_id: Union[int, float] = Field(...)
    query_text: str = Field(..., max_length=500)
    exam_category_filter: Optional[str]=None
    subject_filter: Optional[str]=None
    content_type_filter: Optional[str]=None
    results_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSearchHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    query_text: str = Field(..., max_length=500)
    exam_category_filter: Optional[str]=None
    subject_filter: Optional[str]=None
    content_type_filter: Optional[str]=None
    results_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContent(BaseModel):
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    content_type: str = Field(..., max_length=20)
    exam_category: str = Field(..., max_length=20)
    subject: Optional[str]=None
    chapter: Optional[str]=None
    difficulty: Optional[str]=None
    pyq_year: Optional[Union[int, float]]=None
    frequency_in_exams: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContentId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    content_type: str = Field(..., max_length=20)
    exam_category: str = Field(..., max_length=20)
    subject: Optional[str]=None
    chapter: Optional[str]=None
    difficulty: Optional[str]=None
    pyq_year: Optional[Union[int, float]]=None
    frequency_in_exams: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    exam_goal: Optional[str]=None
    target_year: Optional[Union[int, float]]=None
    streak_count: Union[int, float] = Field(...)
    last_active_date: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    exam_goal: Optional[str]=None
    target_year: Optional[Union[int, float]]=None
    streak_count: Union[int, float] = Field(...)
    last_active_date: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookmarks(BaseModel):
    user_id: Union[int, float] = Field(...)
    content_id: Union[int, float] = Field(...)
    note_text: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookmarksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    content_id: Union[int, float] = Field(...)
    note_text: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetMockTestAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_mock_test_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMockTestAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mock_test_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStreakHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_streak_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreakHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_streak_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDoubtSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_doubt_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDoubtSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_doubt_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContentIdQueryParams(BaseModel):
    """Query parameter validation for get_content_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSearchHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_search_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSearchHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_search_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContentIdQueryParams(BaseModel):
    """Query parameter validation for delete_content_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for get_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
