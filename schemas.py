from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class MaysonPlatformAuthOtp(BaseModel):
    email: str
    otp: str
    validity: Optional[str]=None
    created_at: datetime.time


class ReadMaysonPlatformAuthOtp(BaseModel):
    email: str
    otp: str
    validity: Optional[str]=None
    created_at: datetime.time
    class Config:
        from_attributes = True


class New(BaseModel):
    name: Optional[str]=None
    address: Optional[str]=None


class ReadNew(BaseModel):
    name: Optional[str]=None
    address: Optional[str]=None
    class Config:
        from_attributes = True


class MaysonPlatformAuth(BaseModel):
    email: str
    password: str
    is_verified: Optional[str]=None
    created_at: datetime.time


class ReadMaysonPlatformAuth(BaseModel):
    email: str
    password: str
    is_verified: Optional[str]=None
    created_at: datetime.time
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthOtpEmailLogin(BaseModel):
    email: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutNewIdCopy(BaseModel):
    id: Union[int, float] = Field(...)
    name: Optional[str]=None
    address: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthOtpEmailVerify(BaseModel):
    email: str = Field(..., max_length=100)
    otp: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetNewIdQueryParams(BaseModel):
    """Query parameter validation for get_new_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNewIdQueryParams(BaseModel):
    """Query parameter validation for delete_new_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
