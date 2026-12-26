from fastapi import Depends
from sqlalchemy.orm import Session
from app.api.config.db import get_db
from app.api.repository.CareerRepository import CareerRepository
from app.api.repository.InformationSourceRepository import InformationSourceRepository
from app.api.repository.ModalityRepository import ModalityRepository
from app.api.repository.PasswordResetTokenRepository import PasswordResetTokenRepository
from app.api.repository.StudentRepository import StudentRepository
from app.api.repository.SubjectRepository import SubjectRepository
from app.api.repository.SubtopicRepository import SubtopicRepository
from app.api.repository.TeacherRepository import TeacherRepository
from app.api.repository.UnitRepository import UnitRepository
from app.api.repository.UserRepository import UserRepository
from app.api.service.AuthService import AuthService
from app.api.service.EmailService import EmailService
from app.api.service.SubjectService import SubjectService
from app.api.service.SubjectSyncService import SubjectSyncService
from app.api.service.UserService import UserService

def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Create and provide an AuthService instance with its required dependencies."""

    user_repository = UserRepository(db)
    password_reset_token_repository = PasswordResetTokenRepository(db)
    email_service = EmailService()

    return AuthService(
        db,
        user_repository,
        password_reset_token_repository,
        email_service
    )
    
def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Create and provide a UserService instance with its required dependencies."""

    user_repository = UserRepository(db)
    student_repository = StudentRepository(db)
    teacher_repository = TeacherRepository(db)
    career_repository = CareerRepository(db)
    modality_repository = ModalityRepository(db)

    return UserService(
        db,
        user_repository,
        student_repository,
        teacher_repository,
        career_repository,
        modality_repository
    )

def get_subject_service(db: Session = Depends(get_db)) -> SubjectService:
    """Create and provide a SubjectService instance with its required dependencies."""

    subject_repository = SubjectRepository(db)
    career_repository = CareerRepository(db)
    unit_repository = UnitRepository(db)
    subtopic_repository = SubtopicRepository(db)
    information_source_repository = InformationSourceRepository(db)

    subject_sync_service = SubjectSyncService(
        db=db,
        unit_repository=unit_repository,
        subtopic_repository=subtopic_repository,
        information_source_repository=information_source_repository,
        career_repository=career_repository
    )

    return SubjectService(
        db=db,
        subject_repository=subject_repository,
        subject_sync_service=subject_sync_service
    )