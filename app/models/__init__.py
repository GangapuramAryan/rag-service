"""Import every model here so that simply importing `app.models` registers all
tables on Base.metadata. Anything that needs the schema (table creation,
migrations, tests) imports this package.
"""

from app.models.api_key import ApiKey
from app.models.document import Document
from app.models.query_log import QueryLog
from app.models.user import User

__all__ = ["User", "Document", "ApiKey", "QueryLog"]
