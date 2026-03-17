from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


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


async def get_new_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.New)
    query = query.filter(and_(models.New.id == id))

    new_one = query.first()

    new_one = (
        (new_one.to_dict() if hasattr(new_one, "to_dict") else vars(new_one))
        if new_one
        else new_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"new_one": new_one},
    }
    return res


async def delete_new_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.New)
    query = query.filter(and_(models.New.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        new_deleted = record_to_delete.to_dict()
    else:
        new_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"new_deleted": new_deleted},
    }
    return res


async def get_new(request: Request, db: Session):

    query = db.query(models.New)

    new_all = query.all()
    new_all = [new_data.to_dict() for new_data in new_all] if new_all else new_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"new_all": new_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_otp_email_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthOtpEmailLogin,
):
    email: str = raw_data.email

    login_status: str = "Login initiated"

    random_otp = random.randint(int(100000), int(999999))

    record_to_be_added = {"otp": random_otp, "email": email}
    new_mayson_platform_auth_otp = models.MaysonPlatformAuthOtp(**record_to_be_added)
    db.add(new_mayson_platform_auth_otp)
    db.commit()
    db.refresh(new_mayson_platform_auth_otp)
    post_user_otp = new_mayson_platform_auth_otp.to_dict()

    random_string = str(random_otp)

    email_body = "dear_user_code" + " " + random_string + " " + "end_user_code"

    msg = MIMEMultipart()
    msg["From"] = "abhigyan.pal@backstract.io"
    msg["To"] = raw_data.email
    msg["Subject"] = "Mayson User Registeration"
    jinja_env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = jinja_env.get_template("otp.html")
    body = template.render(otp=random_string)
    msg.attach(MIMEText(body, "html"))
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login("abhigyan.pal@backstract.io", "oxwdkgqzafxcxmuw")
    server.sendmail("abhigyan.pal@backstract.io", raw_data.email, msg.as_string())
    server.quit()

    login_status = "OTP sent to email. Please verify login by going to /verify"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"login_status": login_status},
    }
    return res


async def put_new_id_copy(
    request: Request,
    db: Session,
    raw_data: schemas.PutNewIdCopy,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    address: str = raw_data.address

    query = db.query(models.New)
    query = query.filter(and_(models.New.id == id))
    new_edited_record = query.first()

    if new_edited_record:
        for key, value in {"id": id, "name": name, "address": address}.items():
            setattr(new_edited_record, key, value)

        db.commit()

        db.refresh(new_edited_record)

        new_edited_record = (
            new_edited_record.to_dict()
            if hasattr(new_edited_record, "to_dict")
            else vars(new_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"new_edited_record": new_edited_record},
    }
    return res


async def get_new_copy(request: Request, db: Session):

    query = db.query(models.New)

    new_all = query.all()
    new_all = [new_data.to_dict() for new_data in new_all] if new_all else new_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"new_all": new_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_otp_email_verify(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthOtpEmailVerify,
):
    email: str = raw_data.email
    otp: str = raw_data.otp

    query = db.query(models.MaysonPlatformAuth)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    latest_user = {}  # Creating new dict

    # update latest user

    try:
        latest_user = (
            db.query(models.MaysonPlatformAuthOtp)
            .order_by(models.MaysonPlatformAuthOtp.created_at.desc())
            .limit(1)
            .first()
        )

        latest_user = latest_user.to_dict() if latest_user else None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # http exception if otp not match

    try:
        if latest_user["otp"] != otp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Unauthorized. OTP Verification failed for user.",
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == email))

    user_otp = query.first()

    user_otp = (
        (user_otp.to_dict() if hasattr(user_otp, "to_dict") else vars(user_otp))
        if user_otp
        else user_otp
    )

    import jwt
    from datetime import timezone

    secret_key = """gfxgcvhjbhgcfhvjkhgxfchvgcfchgh"""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 43200),
        "data": latest_user,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    res = {"status": 200, "message": "Login successful", "data": {"jwt": generated_jwt}}
    return res
