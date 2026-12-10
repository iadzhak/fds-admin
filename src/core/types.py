from pydantic import TypeAdapter
from pydantic_extra_types.phone_numbers import PhoneNumber


class E164Phone(PhoneNumber):
    default_region_code = "RU"
    phone_format = "E164"


def Phone(n: str) -> str:
    return TypeAdapter(E164Phone).validate_python(n)
