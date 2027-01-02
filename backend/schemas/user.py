"""Validate names and addresses while preserving the password exactly."""
from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: SecretStr = Field(min_length=8, max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def canonical_email(cls, value):
        return value.strip().casefold() if isinstance(value, str) else value


class Registration(Login):
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    preferred_name: str = Field(default="", max_length=80)

    @field_validator("first_name", "last_name", "preferred_name", mode="before")
    @classmethod
    def trim_name(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("password")
    @classmethod
    def reject_blank(cls, value):
        if not value.get_secret_value().strip():
            raise ValueError("Blank password")
        return value
