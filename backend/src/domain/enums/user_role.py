"""User role enumeration for Role-Based Access Control (RBAC)."""

from enum import Enum


class UserRole(str, Enum):
    PATIENT = "Patient"
    DOCTOR = "Doctor"
    ADMIN = "Admin"
