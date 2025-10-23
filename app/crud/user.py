from app.crud.base import BaseCRUD
from app.database.models import Users

class UserCrud(BaseCRUD):...

user_crud = UserCrud(Users)
