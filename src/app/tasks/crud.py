from src.app.tasks.model import Task
from src.app.tasks.schema import ICreate, IUpdate
from src.core.database.crud import CRUDBase


class CRUDTask(CRUDBase[Task, ICreate, IUpdate]): ...


crud = CRUDTask(Task)
