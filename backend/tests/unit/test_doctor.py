import pytest

from backend.src.domain.entities.doctor import Doctor
from backend.src.domain.exceptions.domain_error import DomainError


def test_create_doctor_success() -> None:
    # Arrange
    full_name = "  Dr. Nguyen Van A  "
    specialty = "Cardiology"
    license_number = "LIC-12345"

    # Act
    doctor = Doctor.create(
        full_name=full_name,
        specialty=specialty,
        license_number=license_number,
    )

    # Assert
    assert doctor.id is not None
    assert doctor.full_name == "Dr. Nguyen Van A"
    assert doctor.specialty == "Cardiology"
    assert doctor.license_number == "LIC-12345"


@pytest.mark.parametrize(
    ("full_name", "specialty", "license_number"),
    [
        ("", "Cardiology", "LIC-12345"),
        ("   ", "Cardiology", "LIC-12345"),
        ("Dr. A", "", "LIC-12345"),
        ("Dr. A", "Cardiology", ""),
        ("Dr. A", "Cardiology", "   "),
    ],
)
def test_create_doctor_raises_domain_error_when_fields_empty(
    full_name: str,
    specialty: str,
    license_number: str,
) -> None:
    # Arrange
    # (dữ liệu đầu vào rỗng/toàn khoảng trắng được truyền từ parametrize)

    # Act & Assert
    with pytest.raises(DomainError):
        Doctor.create(
            full_name=full_name,
            specialty=specialty,
            license_number=license_number,
        )