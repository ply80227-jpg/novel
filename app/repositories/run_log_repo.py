from sqlalchemy.orm import Session

from app.db.models.run_log import RunLog


class RunLogRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, commit: bool = True, refresh: bool = True, **kwargs) -> RunLog:
        run_log = RunLog(**kwargs)
        self.db.add(run_log)
        self.db.flush()
        if commit:
            self.db.commit()
        if refresh:
            self.db.refresh(run_log)
        return run_log
