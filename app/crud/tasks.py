from app.crud.base import BaseCRUD
from app.database.models import Tasks

class TasksCrud(BaseCRUD):...


tasks_crud = TasksCrud(Tasks)