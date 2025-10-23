from app.crud.base import BaseCRUD
from app.database.models import ApiToken
class TokeCrud(BaseCRUD):...

token_crud = TokeCrud(ApiToken)
