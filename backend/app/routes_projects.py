"""Routes projets protégées par la matrice RBAC (`can()`)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as OrmSession

from .deps import enforce, get_db, require_user
from .models import Project, ProjectMember, Step, Task, User
from .rbac import can, is_project_member, matrix_permission

router = APIRouter(prefix="/api/projects", tags=["projects"])


class TaskCreate(BaseModel):
    title: str


def _authorized_projects(db: OrmSession, user: User) -> list[Project]:
    if user.role == "ceo":
        return db.query(Project).order_by(Project.id).all()
    return (
        db.query(Project)
        .join(ProjectMember, ProjectMember.project_id == Project.id)
        .filter(ProjectMember.user_id == user.id)
        .order_by(Project.id)
        .all()
    )


def _serialize_project(project: Project) -> dict:
    return {
        "id": project.id,
        "name": project.name,
        "location": project.location,
        "status": project.status,
    }


@router.get("")
def list_projects(user: User = Depends(require_user), db: OrmSession = Depends(get_db)):
    return [_serialize_project(project) for project in _authorized_projects(db, user)]


@router.get("/{project_id}/steps")
def list_steps(
    project_id: int, user: User = Depends(require_user), db: OrmSession = Depends(get_db)
):
    if user.role != "ceo" and not is_project_member(db, user.id, project_id):
        raise HTTPException(status_code=403, detail="Accès refusé")
    steps = db.query(Step).filter(Step.project_id == project_id).order_by(Step.position).all()
    return [
        {
            "key": step.key,
            "position": step.position,
            "title": step.title,
            "service": step.service,
            "permission": matrix_permission(user.role, step.key),
        }
        for step in steps
        if can(db, user, "read", project_id, step.key)
    ]


@router.get("/{project_id}/steps/{step_key}")
def get_step(
    project_id: int,
    step_key: str,
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    enforce(db, user, "read", project_id, step_key)
    step = (
        db.query(Step)
        .filter(Step.project_id == project_id, Step.key == step_key)
        .first()
    )
    if step is None:
        raise HTTPException(status_code=404, detail="Étape introuvable")
    return {
        "key": step.key,
        "position": step.position,
        "title": step.title,
        "service": step.service,
        "permission": matrix_permission(user.role, step.key),
    }


@router.get("/{project_id}/tasks")
def list_tasks(
    project_id: int, user: User = Depends(require_user), db: OrmSession = Depends(get_db)
):
    if user.role != "ceo" and not is_project_member(db, user.id, project_id):
        raise HTTPException(status_code=403, detail="Accès refusé")
    tasks = db.query(Task).filter(Task.project_id == project_id).order_by(Task.id).all()
    result = []
    for task in tasks:
        if not can(db, user, "read", project_id, task.step.key):
            continue
        result.append(
            {
                "id": task.id,
                "title": task.title,
                "status": task.status,
                "step": task.step.key,
                "assignee_id": task.assignee_id,
            }
        )
    return result


@router.post("/{project_id}/steps/{step_key}/tasks", status_code=201)
def create_task(
    project_id: int,
    step_key: str,
    payload: TaskCreate,
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    enforce(db, user, "write", project_id, step_key)
    step = (
        db.query(Step)
        .filter(Step.project_id == project_id, Step.key == step_key)
        .first()
    )
    if step is None:
        raise HTTPException(status_code=404, detail="Étape introuvable")
    task = Task(
        project_id=project_id,
        step_id=step.id,
        title=payload.title.strip()[:255],
        assignee_id=user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"id": task.id, "title": task.title, "status": task.status, "step": step.key}
