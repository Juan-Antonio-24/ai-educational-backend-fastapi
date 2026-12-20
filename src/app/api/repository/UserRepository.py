from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, aliased, selectinload
from app.api.model.User import User
from app.api.model.Student import Student
from app.api.model.Teacher import Teacher
from app.api.model.Career import Career
from app.api.dto.UserDTO import UserFilterDTO

class UserRepository:
    """Repository for managing user database operations."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        """Retrieve a user by their ID."""

        return self.db.get(User, user_id)
    
    def get_by_id_with_profiles(self, user_id: int) -> User | None:
        """Retrieve a user by their ID with profile relationships."""

        statement = (
            select(User)
            .options(
                selectinload(User.student).selectinload(Student.career),
                selectinload(User.student).selectinload(Student.modality),
                selectinload(User.teacher).selectinload(Teacher.academy)
            )
            .where(User.id == user_id)
        )

        return self.db.scalar(statement)

    def get_by_email(self, email: str) -> User | None:
        """Retrieve a user by their email address."""

        statement = (
            select(User)
            .options(
                selectinload(User.student).selectinload(Student.career),
                selectinload(User.student).selectinload(Student.modality),
                selectinload(User.teacher).selectinload(Teacher.academy)
            )
            .where(func.lower(User.email) == email.lower())
        )

        return self.db.scalar(statement)

    def _apply_filters(self, statement, filters: UserFilterDTO) -> Select:
        """Apply the specified filters to a user query."""

        student_career = aliased(Career)
        teacher_academy = aliased(Career)

        statement = (
            statement
            .outerjoin(User.student)
            .outerjoin(student_career, Student.career_id == student_career.id)
            .outerjoin(User.teacher)
            .outerjoin(teacher_academy, Teacher.academy_id == teacher_academy.id)
        )

        if filters.full_name and filters.full_name.strip():
            full_name = f"%{filters.full_name.strip()}%"

            user_full_name = func.concat_ws(
                " ",
                User.name,
                User.last_name_paternal,
                User.last_name_maternal
            )

            statement = statement.where(
                func.unaccent(user_full_name).ilike(
                    func.unaccent(full_name)
                )
            )

        if filters.email:
            statement = statement.where(
                func.unaccent(User.email).ilike(
                    func.unaccent(f"%{filters.email}%")
                )
            )

        if filters.role:
            statement = statement.where(User.role == filters.role)

        if filters.control_number:
            statement = statement.where(
                func.unaccent(Student.control_number).ilike(
                    func.unaccent(f"%{filters.control_number}%")
                )
            )

        if filters.fingerprint_number:
            statement = statement.where(
                func.unaccent(Teacher.fingerprint_number).ilike(
                    func.unaccent(f"%{filters.fingerprint_number}%")
                )
            )

        academic_conditions = []

        if filters.career:
            academic_conditions.extend(
                [
                    func.unaccent(student_career.name).ilike(
                        func.unaccent(f"%{career}%")
                    )
                    for career in filters.career
                ]
            )

        if filters.academy:
            academic_conditions.extend(
                [
                    func.unaccent(teacher_academy.name).ilike(
                        func.unaccent(f"%{academy}%")
                    )
                    for academy in filters.academy
                ]
            )

        if academic_conditions:
            statement = statement.where(or_(*academic_conditions))

        if filters.semester is not None:
            statement = statement.where(
                Student.semester == filters.semester
            )

        return statement

    def get_filtered(self, filters: UserFilterDTO, skip: int, limit: int) -> list[User]:
        """Retrieve users matching the specified filters."""

        statement = self._apply_filters(
            select(User).options(
                selectinload(User.student).selectinload(Student.career),
                selectinload(User.student).selectinload(Student.modality),
                selectinload(User.teacher).selectinload(Teacher.academy)
            ),
            filters
        )

        statement = (
            statement
            .order_by(User.id)
            .offset(skip)
            .limit(limit)
        )

        return self.db.scalars(statement).all()

    def count_filtered(self, filters: UserFilterDTO) -> int:
        """Count users matching the specified filters."""

        statement = self._apply_filters(
            select(func.count(User.id)),
            filters
        )

        return self.db.scalar(statement) or 0

    def create(self, user: User) -> User:
        """Add a user to the database session."""
        
        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)

        return user

    def update(self, user: User) -> User:
        """Update an existing user."""
        
        self.db.flush()

        return user

    def delete(self, user: User) -> None:
        """Delete an existing user."""
        
        self.db.delete(user)

    def exists_by_email(self, email: str) -> bool:
        """Check whether a user exists with the given email address."""
        
        statement = select(User.id).where(
            func.lower(User.email) == email.lower()
        )

        return self.db.scalar(statement) is not None