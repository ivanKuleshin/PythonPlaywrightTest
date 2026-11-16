from enum import StrEnum


class UserKey(StrEnum):
    # keys for the saucedemo_users map; the value is the saucedemo.com username
    STANDARD_USER = "standard_user"
    VISUAL_USER = "visual_user"
