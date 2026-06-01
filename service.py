from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_content(
    request: Request,
    db: Session,
):

    query = db.query(models.Content)

    content_all = query.all()
    content_all = (
        [new_data.to_dict() for new_data in content_all] if content_all else content_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_all": content_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtb250eW1wc2Nsb2tAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiOGZkZDAwYzUwZTQzNDAwNjk2ZTBmYTlmYWYyYWIwM2IiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiR09MRFRWIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgwOTAyMzM0LCAiZXhwaXJ5X3RpbWUiOiAxNzgwOTAyMzM0fXmJOaBA6DcCUXM_n6cnqbPtjgfmoBM-YpXVPMhxTpNslAeb78-YZV3xkeXeG97-B_njfTBM_7nu6qLmLcIERA8",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_799df1abb0614c97af0a450fdb5633c7",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """8SnBq0MPjRnIUkd2lc0Rueh5-lClKhGcPy9oYHX7zwM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """8SnBq0MPjRnIUkd2lc0Rueh5-lClKhGcPy9oYHX7zwM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_streak_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreakHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    activity_date: str = convert_to_datetime(raw_data.activity_date)
    minutes_studied: Union[int, float] = raw_data.minutes_studied
    content_items_accessed: Union[int, float] = raw_data.content_items_accessed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "activity_date": activity_date,
        "created_at_dt": created_at_dt,
        "minutes_studied": minutes_studied,
        "content_items_accessed": content_items_accessed,
    }
    new_streak_history = models.StreakHistory(**record_to_be_added)
    db.add(new_streak_history)
    db.commit()
    db.refresh(new_streak_history)
    streak_history_inserted_record = new_streak_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_inserted_record": streak_history_inserted_record},
    }
    return res


async def get_mock_test_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.MockTestAttempts)

    mock_test_attempts_all = query.all()
    mock_test_attempts_all = (
        [new_data.to_dict() for new_data in mock_test_attempts_all]
        if mock_test_attempts_all
        else mock_test_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_attempts_all": mock_test_attempts_all},
    }
    return res


async def get_mock_test_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockTestAttempts)
    query = query.filter(and_(models.MockTestAttempts.id == id))

    mock_test_attempts_one = query.first()

    mock_test_attempts_one = (
        (
            mock_test_attempts_one.to_dict()
            if hasattr(mock_test_attempts_one, "to_dict")
            else vars(mock_test_attempts_one)
        )
        if mock_test_attempts_one
        else mock_test_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_attempts_one": mock_test_attempts_one},
    }
    return res


async def post_mock_test_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostMockTestAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    content_id: Union[int, float] = raw_data.content_id
    total_score: float = raw_data.total_score
    max_score: float = raw_data.max_score
    accuracy_percentage: float = raw_data.accuracy_percentage
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    biology_score: float = raw_data.biology_score
    physics_score: float = raw_data.physics_score
    chemistry_score: float = raw_data.chemistry_score
    mathematics_score: float = raw_data.mathematics_score
    rank_estimate: Union[int, float] = raw_data.rank_estimate
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "max_score": max_score,
        "content_id": content_id,
        "total_score": total_score,
        "biology_score": biology_score,
        "physics_score": physics_score,
        "rank_estimate": rank_estimate,
        "chemistry_score": chemistry_score,
        "completed_at_dt": completed_at_dt,
        "mathematics_score": mathematics_score,
        "time_taken_seconds": time_taken_seconds,
        "accuracy_percentage": accuracy_percentage,
    }
    new_mock_test_attempts = models.MockTestAttempts(**record_to_be_added)
    db.add(new_mock_test_attempts)
    db.commit()
    db.refresh(new_mock_test_attempts)
    mock_test_attempts_inserted_record = new_mock_test_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_test_attempts_inserted_record": mock_test_attempts_inserted_record
        },
    }
    return res


async def put_mock_test_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMockTestAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    content_id: Union[int, float] = raw_data.content_id
    total_score: float = raw_data.total_score
    max_score: float = raw_data.max_score
    accuracy_percentage: float = raw_data.accuracy_percentage
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    biology_score: float = raw_data.biology_score
    physics_score: float = raw_data.physics_score
    chemistry_score: float = raw_data.chemistry_score
    mathematics_score: float = raw_data.mathematics_score
    rank_estimate: Union[int, float] = raw_data.rank_estimate
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.MockTestAttempts)
    query = query.filter(and_(models.MockTestAttempts.id == id))
    mock_test_attempts_edited_record = query.first()

    if mock_test_attempts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "max_score": max_score,
            "content_id": content_id,
            "total_score": total_score,
            "biology_score": biology_score,
            "physics_score": physics_score,
            "rank_estimate": rank_estimate,
            "chemistry_score": chemistry_score,
            "completed_at_dt": completed_at_dt,
            "mathematics_score": mathematics_score,
            "time_taken_seconds": time_taken_seconds,
            "accuracy_percentage": accuracy_percentage,
        }.items():
            setattr(mock_test_attempts_edited_record, key, value)

        db.commit()

        db.refresh(mock_test_attempts_edited_record)

        mock_test_attempts_edited_record = (
            mock_test_attempts_edited_record.to_dict()
            if hasattr(mock_test_attempts_edited_record, "to_dict")
            else vars(mock_test_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_attempts_edited_record": mock_test_attempts_edited_record},
    }
    return res


async def delete_mock_test_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockTestAttempts)
    query = query.filter(and_(models.MockTestAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mock_test_attempts_deleted = record_to_delete.to_dict()
    else:
        mock_test_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_attempts_deleted": mock_test_attempts_deleted},
    }
    return res


async def get_streak_history(
    request: Request,
    db: Session,
):

    query = db.query(models.StreakHistory)

    streak_history_all = query.all()
    streak_history_all = (
        [new_data.to_dict() for new_data in streak_history_all]
        if streak_history_all
        else streak_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_all": streak_history_all},
    }
    return res


async def get_streak_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakHistory)
    query = query.filter(and_(models.StreakHistory.id == id))

    streak_history_one = query.first()

    streak_history_one = (
        (
            streak_history_one.to_dict()
            if hasattr(streak_history_one, "to_dict")
            else vars(streak_history_one)
        )
        if streak_history_one
        else streak_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_one": streak_history_one},
    }
    return res


async def put_streak_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreakHistoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    activity_date: str = convert_to_datetime(raw_data.activity_date)
    minutes_studied: Union[int, float] = raw_data.minutes_studied
    content_items_accessed: Union[int, float] = raw_data.content_items_accessed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StreakHistory)
    query = query.filter(and_(models.StreakHistory.id == id))
    streak_history_edited_record = query.first()

    if streak_history_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "activity_date": activity_date,
            "created_at_dt": created_at_dt,
            "minutes_studied": minutes_studied,
            "content_items_accessed": content_items_accessed,
        }.items():
            setattr(streak_history_edited_record, key, value)

        db.commit()

        db.refresh(streak_history_edited_record)

        streak_history_edited_record = (
            streak_history_edited_record.to_dict()
            if hasattr(streak_history_edited_record, "to_dict")
            else vars(streak_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_edited_record": streak_history_edited_record},
    }
    return res


async def delete_streak_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakHistory)
    query = query.filter(and_(models.StreakHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        streak_history_deleted = record_to_delete.to_dict()
    else:
        streak_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_deleted": streak_history_deleted},
    }
    return res


async def get_user_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProgress)

    user_progress_all = query.all()
    user_progress_all = (
        [new_data.to_dict() for new_data in user_progress_all]
        if user_progress_all
        else user_progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_all": user_progress_all},
    }
    return res


async def get_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    user_progress_one = query.first()

    user_progress_one = (
        (
            user_progress_one.to_dict()
            if hasattr(user_progress_one, "to_dict")
            else vars(user_progress_one)
        )
        if user_progress_one
        else user_progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_one": user_progress_one},
    }
    return res


async def post_user_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProgress,
):
    user_id: Union[int, float] = raw_data.user_id
    content_id: Union[int, float] = raw_data.content_id
    status: str = raw_data.status
    score: float = raw_data.score
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    bookmarked: Union[int, float] = raw_data.bookmarked
    flagged_for_review: Union[int, float] = raw_data.flagged_for_review
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "score": score,
        "status": status,
        "user_id": user_id,
        "bookmarked": bookmarked,
        "content_id": content_id,
        "updated_at_dt": updated_at_dt,
        "flagged_for_review": flagged_for_review,
        "time_spent_seconds": time_spent_seconds,
    }
    new_user_progress = models.UserProgress(**record_to_be_added)
    db.add(new_user_progress)
    db.commit()
    db.refresh(new_user_progress)
    user_progress_inserted_record = new_user_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_inserted_record": user_progress_inserted_record},
    }
    return res


async def put_user_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProgressId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    content_id: Union[int, float] = raw_data.content_id
    status: str = raw_data.status
    score: float = raw_data.score
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    bookmarked: Union[int, float] = raw_data.bookmarked
    flagged_for_review: Union[int, float] = raw_data.flagged_for_review
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))
    user_progress_edited_record = query.first()

    if user_progress_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "status": status,
            "user_id": user_id,
            "bookmarked": bookmarked,
            "content_id": content_id,
            "updated_at_dt": updated_at_dt,
            "flagged_for_review": flagged_for_review,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(user_progress_edited_record, key, value)

        db.commit()

        db.refresh(user_progress_edited_record)

        user_progress_edited_record = (
            user_progress_edited_record.to_dict()
            if hasattr(user_progress_edited_record, "to_dict")
            else vars(user_progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_edited_record": user_progress_edited_record},
    }
    return res


async def delete_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_progress_deleted = record_to_delete.to_dict()
    else:
        user_progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_deleted": user_progress_deleted},
    }
    return res


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    streak_reminders: Union[int, float] = raw_data.streak_reminders
    mock_test_alerts: Union[int, float] = raw_data.mock_test_alerts
    new_content_alerts: Union[int, float] = raw_data.new_content_alerts
    weekly_progress_summary: Union[int, float] = raw_data.weekly_progress_summary
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "updated_at_dt": updated_at_dt,
        "mock_test_alerts": mock_test_alerts,
        "streak_reminders": streak_reminders,
        "new_content_alerts": new_content_alerts,
        "weekly_progress_summary": weekly_progress_summary,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    streak_reminders: Union[int, float] = raw_data.streak_reminders
    mock_test_alerts: Union[int, float] = raw_data.mock_test_alerts
    new_content_alerts: Union[int, float] = raw_data.new_content_alerts
    weekly_progress_summary: Union[int, float] = raw_data.weekly_progress_summary
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "updated_at_dt": updated_at_dt,
            "mock_test_alerts": mock_test_alerts,
            "streak_reminders": streak_reminders,
            "new_content_alerts": new_content_alerts,
            "weekly_progress_summary": weekly_progress_summary,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
    }
    return res


async def get_doubt_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.DoubtSessions)

    doubt_sessions_all = query.all()
    doubt_sessions_all = (
        [new_data.to_dict() for new_data in doubt_sessions_all]
        if doubt_sessions_all
        else doubt_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubt_sessions_all": doubt_sessions_all},
    }
    return res


async def get_doubt_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoubtSessions)
    query = query.filter(and_(models.DoubtSessions.id == id))

    doubt_sessions_one = query.first()

    doubt_sessions_one = (
        (
            doubt_sessions_one.to_dict()
            if hasattr(doubt_sessions_one, "to_dict")
            else vars(doubt_sessions_one)
        )
        if doubt_sessions_one
        else doubt_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubt_sessions_one": doubt_sessions_one},
    }
    return res


async def post_doubt_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostDoubtSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    query_image_url: str = raw_data.query_image_url
    ai_response: str = raw_data.ai_response
    related_subject: str = raw_data.related_subject
    related_chapter: str = raw_data.related_chapter
    related_content_id: Union[int, float] = raw_data.related_content_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "query_text": query_text,
        "ai_response": ai_response,
        "created_at_dt": created_at_dt,
        "query_image_url": query_image_url,
        "related_chapter": related_chapter,
        "related_subject": related_subject,
        "related_content_id": related_content_id,
    }
    new_doubt_sessions = models.DoubtSessions(**record_to_be_added)
    db.add(new_doubt_sessions)
    db.commit()
    db.refresh(new_doubt_sessions)
    doubt_sessions_inserted_record = new_doubt_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubt_sessions_inserted_record": doubt_sessions_inserted_record},
    }
    return res


async def put_doubt_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDoubtSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    query_image_url: str = raw_data.query_image_url
    ai_response: str = raw_data.ai_response
    related_subject: str = raw_data.related_subject
    related_chapter: str = raw_data.related_chapter
    related_content_id: Union[int, float] = raw_data.related_content_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DoubtSessions)
    query = query.filter(and_(models.DoubtSessions.id == id))
    doubt_sessions_edited_record = query.first()

    if doubt_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "query_text": query_text,
            "ai_response": ai_response,
            "created_at_dt": created_at_dt,
            "query_image_url": query_image_url,
            "related_chapter": related_chapter,
            "related_subject": related_subject,
            "related_content_id": related_content_id,
        }.items():
            setattr(doubt_sessions_edited_record, key, value)

        db.commit()

        db.refresh(doubt_sessions_edited_record)

        doubt_sessions_edited_record = (
            doubt_sessions_edited_record.to_dict()
            if hasattr(doubt_sessions_edited_record, "to_dict")
            else vars(doubt_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubt_sessions_edited_record": doubt_sessions_edited_record},
    }
    return res


async def delete_doubt_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoubtSessions)
    query = query.filter(and_(models.DoubtSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        doubt_sessions_deleted = record_to_delete.to_dict()
    else:
        doubt_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubt_sessions_deleted": doubt_sessions_deleted},
    }
    return res


async def get_content_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Content)
    query = query.filter(and_(models.Content.id == id))

    content_one = query.first()

    content_one = (
        (
            content_one.to_dict()
            if hasattr(content_one, "to_dict")
            else vars(content_one)
        )
        if content_one
        else content_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_one": content_one},
    }
    return res


async def get_search_history(
    request: Request,
    db: Session,
):

    query = db.query(models.SearchHistory)

    search_history_all = query.all()
    search_history_all = (
        [new_data.to_dict() for new_data in search_history_all]
        if search_history_all
        else search_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_history_all": search_history_all},
    }
    return res


async def get_search_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchHistory)
    query = query.filter(and_(models.SearchHistory.id == id))

    search_history_one = query.first()

    search_history_one = (
        (
            search_history_one.to_dict()
            if hasattr(search_history_one, "to_dict")
            else vars(search_history_one)
        )
        if search_history_one
        else search_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_history_one": search_history_one},
    }
    return res


async def post_search_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostSearchHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    exam_category_filter: str = raw_data.exam_category_filter
    subject_filter: str = raw_data.subject_filter
    content_type_filter: str = raw_data.content_type_filter
    results_count: Union[int, float] = raw_data.results_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "query_text": query_text,
        "created_at_dt": created_at_dt,
        "results_count": results_count,
        "subject_filter": subject_filter,
        "content_type_filter": content_type_filter,
        "exam_category_filter": exam_category_filter,
    }
    new_search_history = models.SearchHistory(**record_to_be_added)
    db.add(new_search_history)
    db.commit()
    db.refresh(new_search_history)
    search_history_inserted_record = new_search_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_history_inserted_record": search_history_inserted_record},
    }
    return res


async def put_search_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSearchHistoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    exam_category_filter: str = raw_data.exam_category_filter
    subject_filter: str = raw_data.subject_filter
    content_type_filter: str = raw_data.content_type_filter
    results_count: Union[int, float] = raw_data.results_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SearchHistory)
    query = query.filter(and_(models.SearchHistory.id == id))
    search_history_edited_record = query.first()

    if search_history_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "query_text": query_text,
            "created_at_dt": created_at_dt,
            "results_count": results_count,
            "subject_filter": subject_filter,
            "content_type_filter": content_type_filter,
            "exam_category_filter": exam_category_filter,
        }.items():
            setattr(search_history_edited_record, key, value)

        db.commit()

        db.refresh(search_history_edited_record)

        search_history_edited_record = (
            search_history_edited_record.to_dict()
            if hasattr(search_history_edited_record, "to_dict")
            else vars(search_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_history_edited_record": search_history_edited_record},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_search_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchHistory)
    query = query.filter(and_(models.SearchHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        search_history_deleted = record_to_delete.to_dict()
    else:
        search_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_history_deleted": search_history_deleted},
    }
    return res


async def post_content(
    request: Request,
    db: Session,
    raw_data: schemas.PostContent,
):
    title: str = raw_data.title
    body: str = raw_data.body
    content_type: str = raw_data.content_type
    exam_category: str = raw_data.exam_category
    subject: str = raw_data.subject
    chapter: str = raw_data.chapter
    difficulty: str = raw_data.difficulty
    pyq_year: Union[int, float] = raw_data.pyq_year
    frequency_in_exams: Union[int, float] = raw_data.frequency_in_exams
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "chapter": chapter,
        "subject": subject,
        "pyq_year": pyq_year,
        "difficulty": difficulty,
        "content_type": content_type,
        "created_at_dt": created_at_dt,
        "exam_category": exam_category,
        "updated_at_dt": updated_at_dt,
        "frequency_in_exams": frequency_in_exams,
    }
    new_content = models.Content(**record_to_be_added)
    db.add(new_content)
    db.commit()
    db.refresh(new_content)
    content_inserted_record = new_content.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_inserted_record": content_inserted_record},
    }
    return res


async def put_content_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContentId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    body: str = raw_data.body
    content_type: str = raw_data.content_type
    exam_category: str = raw_data.exam_category
    subject: str = raw_data.subject
    chapter: str = raw_data.chapter
    difficulty: str = raw_data.difficulty
    pyq_year: Union[int, float] = raw_data.pyq_year
    frequency_in_exams: Union[int, float] = raw_data.frequency_in_exams
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Content)
    query = query.filter(and_(models.Content.id == id))
    content_edited_record = query.first()

    if content_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "chapter": chapter,
            "subject": subject,
            "pyq_year": pyq_year,
            "difficulty": difficulty,
            "content_type": content_type,
            "created_at_dt": created_at_dt,
            "exam_category": exam_category,
            "updated_at_dt": updated_at_dt,
            "frequency_in_exams": frequency_in_exams,
        }.items():
            setattr(content_edited_record, key, value)

        db.commit()

        db.refresh(content_edited_record)

        content_edited_record = (
            content_edited_record.to_dict()
            if hasattr(content_edited_record, "to_dict")
            else vars(content_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_edited_record": content_edited_record},
    }
    return res


async def delete_content_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Content)
    query = query.filter(and_(models.Content.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        content_deleted = record_to_delete.to_dict()
    else:
        content_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_deleted": content_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    exam_goal: str = raw_data.exam_goal
    target_year: Union[int, float] = raw_data.target_year
    streak_count: Union[int, float] = raw_data.streak_count
    last_active_date: str = convert_to_datetime(raw_data.last_active_date)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "exam_goal": exam_goal,
        "target_year": target_year,
        "streak_count": streak_count,
        "updated_at_dt": updated_at_dt,
        "last_active_date": last_active_date,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    exam_goal: str = raw_data.exam_goal
    target_year: Union[int, float] = raw_data.target_year
    streak_count: Union[int, float] = raw_data.streak_count
    last_active_date: str = convert_to_datetime(raw_data.last_active_date)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "exam_goal": exam_goal,
            "target_year": target_year,
            "streak_count": streak_count,
            "updated_at_dt": updated_at_dt,
            "last_active_date": last_active_date,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_bookmarks(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookmarks)

    bookmarks_all = query.all()
    bookmarks_all = (
        [new_data.to_dict() for new_data in bookmarks_all]
        if bookmarks_all
        else bookmarks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_all": bookmarks_all},
    }
    return res


async def get_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))

    bookmarks_one = query.first()

    bookmarks_one = (
        (
            bookmarks_one.to_dict()
            if hasattr(bookmarks_one, "to_dict")
            else vars(bookmarks_one)
        )
        if bookmarks_one
        else bookmarks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_one": bookmarks_one},
    }
    return res


async def post_bookmarks(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookmarks,
):
    user_id: Union[int, float] = raw_data.user_id
    content_id: Union[int, float] = raw_data.content_id
    note_text: str = raw_data.note_text
    pinned: Union[int, float] = raw_data.pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "pinned": pinned,
        "user_id": user_id,
        "note_text": note_text,
        "content_id": content_id,
        "created_at_dt": created_at_dt,
    }
    new_bookmarks = models.Bookmarks(**record_to_be_added)
    db.add(new_bookmarks)
    db.commit()
    db.refresh(new_bookmarks)
    bookmarks_inserted_record = new_bookmarks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_inserted_record": bookmarks_inserted_record},
    }
    return res


async def put_bookmarks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookmarksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    content_id: Union[int, float] = raw_data.content_id
    note_text: str = raw_data.note_text
    pinned: Union[int, float] = raw_data.pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))
    bookmarks_edited_record = query.first()

    if bookmarks_edited_record:
        for key, value in {
            "id": id,
            "pinned": pinned,
            "user_id": user_id,
            "note_text": note_text,
            "content_id": content_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(bookmarks_edited_record, key, value)

        db.commit()

        db.refresh(bookmarks_edited_record)

        bookmarks_edited_record = (
            bookmarks_edited_record.to_dict()
            if hasattr(bookmarks_edited_record, "to_dict")
            else vars(bookmarks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_edited_record": bookmarks_edited_record},
    }
    return res


async def delete_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookmarks_deleted = record_to_delete.to_dict()
    else:
        bookmarks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_deleted": bookmarks_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """8SnBq0MPjRnIUkd2lc0Rueh5-lClKhGcPy9oYHX7zwM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
