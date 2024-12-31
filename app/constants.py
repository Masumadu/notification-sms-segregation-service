import enum

# App Environment
TESTING_ENVIRONMENT = "testing"
PRODUCTION_ENVIRONMENT = "production"
UAT_ENVIRONMENT = "uat"
DEVELOPMENT_ENVIRONMENT = "development"

SMS_DISPATCH_SIZE = 200
SMS_BATCH_TOPIC = "{}_batch"


class SortOrderEnum(enum.Enum):
    asc = "asc"
    desc = "desc"


class NetworkProviderEnum(enum.Enum):
    telecel = "telecel"
    mtn = "mtn"
    airteltigo = "airteltigo"
