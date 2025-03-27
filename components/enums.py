from enum import IntEnum


class PanelModulesStatus(IntEnum):
    DISABLED = 0
    ENABLED = 1


class PanelDefaultModules(IntEnum):
    USER_LEVEL_SYSTEM = 10


class ServiceSyncType(IntEnum):
    EDIT_SERVICE = 1
    EDIT_DISCOUNT = 2
    EDIT_CUSTOM_RATE = 3
    CHANGE_LEVEL = 4
    EDIT_LEVEL_SERVICE_DISCOUNT = 5
    SERVICE_SYNC_CHECKER = 6


class UserPriceMode(IntEnum):
    VALUE = 0
    PERCENT = 1
