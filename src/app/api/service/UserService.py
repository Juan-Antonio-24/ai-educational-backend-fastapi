from math import ceil
from sqlalchemy.orm import Session
from app.api.config.security import hash_password
from app.api.dto.StudentDTO import StudentCreateDTO
from app.api.dto.TeacherDTO import TeacherCreateDTO
from app.api.dto.UserDTO import UserCreateDTO, UserFilterDTO, UserPaginatedResponseDTO, UserResponseDTO, UserTableResponseDTO, UserUpdateDTO
from app.api.exception.CareerException import career_not_found
from app.api.exception.ModalityException import modality_not_found
from app.api.exception.UserException import control_number_already_exists, email_already_exists, fingerprint_number_already_exists, profile_not_allowed_for_role, student_profile_not_found, teacher_profile_not_found, user_not_found
from app.api.model.Role import Role
from app.api.model.Student import Student
from app.api.model.Teacher import Teacher
from app.api.model.User import User
from app.api.repository.CareerRepository import CareerRepository
from app.api.repository.ModalityRepository import ModalityRepository
from app.api.repository.StudentRepository import StudentRepository
from app.api.repository.TeacherRepository import TeacherRepository
from app.api.repository.UserRepository import UserRepository

class UserService:
    """Service responsible for user business logic."""

    def __init__(self, db: Session, user_repository: UserRepository, student_repository: StudentRepository, teacher_repository: TeacherRepository, career_repository: CareerRepository, modality_repository: ModalityRepository):
        """Initialize the service with its repositories."""

        self.db = db
        self.user_repository = user_repository
        self.student_repository = student_repository
        self.teacher_repository = teacher_repository
        self.career_repository = career_repository
        self.modality_repository = modality_repository


    def create(self, data: UserCreateDTO) -> UserResponseDTO:
        """Create a user and its corresponding profile."""

        email = str(data.email).strip().lower()

        # Check whether the email is already registered.
        if self.user_repository.exists_by_email(email):
            raise email_already_exists()

        # Validate the corresponding profile identifier.
        if data.role == Role.STUDENT:
            assert data.student is not None

            control_number = data.student.control_number.strip().upper()

            if self.student_repository.exists_by_control_number(control_number):
                raise control_number_already_exists()
            
            if self.career_repository.get_by_id(data.student.career_id) is None:
                raise career_not_found()

            if self.modality_repository.get_by_id(data.student.modality_id) is None:
                raise modality_not_found()

        elif data.role == Role.TEACHER:
            assert data.teacher is not None

            fingerprint_number = data.teacher.fingerprint_number.strip()

            if self.teacher_repository.exists_by_fingerprint_number(fingerprint_number):
                raise fingerprint_number_already_exists()
            
            if self.career_repository.get_by_id(data.teacher.academy_id) is None:
                raise career_not_found()

        try:
            # Create the user.
            user = User(
                email=email,
                name=data.name.strip(),
                last_name_paternal=data.last_name_paternal.strip(),
                last_name_maternal=(
                    data.last_name_maternal.strip()
                    if data.last_name_maternal
                    else None
                ),
                hashed_password=hash_password(data.password),
                role=data.role
            )

            self.user_repository.create(user)

            # Create the corresponding student profile.
            if data.role == Role.STUDENT:
                student = Student(
                    control_number=control_number,
                    semester=data.student.semester,
                    career_id=data.student.career_id,
                    modality_id=data.student.modality_id,
                    user_id=user.id
                )

                self.student_repository.create(student)

            # Create the corresponding teacher profile.
            elif data.role == Role.TEACHER:
                teacher = Teacher(
                    fingerprint_number=fingerprint_number,
                    academy_id=data.teacher.academy_id,
                    user_id=user.id
                )

                self.teacher_repository.create(teacher)

            self.db.commit()

            user = self.user_repository.get_by_id_with_profiles(user.id)

            return UserResponseDTO.model_validate(user)

        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, user_id: int) -> UserResponseDTO:
        """Retrieve a user by their ID with their complete profile."""

        user = self.user_repository.get_by_id_with_profiles(user_id)

        if user is None:
            raise user_not_found()

        return UserResponseDTO.model_validate(user)

    def get_by_email(self, email: str) -> UserResponseDTO:
        """Retrieve a user by their email address."""
        email = email.strip().lower()

        user = self.user_repository.get_by_email(email)

        if user is None:
            raise user_not_found()

        return UserResponseDTO.model_validate(user)

    
    def update(self, user_id: int, data: UserUpdateDTO) -> UserResponseDTO:
        """Update an existing user's general information."""

        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise user_not_found()

        updates = data.model_dump(exclude_unset=True)
        
        # Validate that the submitted profile matches the user's role.
        if "student" in updates and updates["student"] is not None:
            if user.role != Role.STUDENT:
                raise profile_not_allowed_for_role()

        if "teacher" in updates and updates["teacher"] is not None:
            if user.role != Role.TEACHER:
                raise profile_not_allowed_for_role()

        try:
            # Validate and normalize the email.
            if "email" in updates and updates["email"] is not None:
                email = str(updates["email"]).strip().lower()

                existing_user = self.user_repository.get_by_email(email)

                if existing_user is not None and existing_user.id != user.id:
                    raise email_already_exists()

                user.email = email

            # Update the user's general information.
            if "name" in updates and updates["name"] is not None:
                user.name = updates["name"].strip()

            if "last_name_paternal" in updates and updates["last_name_paternal"] is not None:
                user.last_name_paternal = updates["last_name_paternal"].strip()

            if "last_name_maternal" in updates:
                user.last_name_maternal = (
                    updates["last_name_maternal"].strip()
                    if updates["last_name_maternal"]
                    else None
                )

            if "profile_picture_url" in updates:
                user.profile_picture_url = updates["profile_picture_url"]
                
            # Update the student profile.
            if "student" in updates and updates["student"] is not None:
                student = self.student_repository.get_by_user_id(user.id)

                if student is None:
                    raise student_profile_not_found()

                student_updates = updates["student"]

                # Validate and normalize the control number.
                if student_updates.get("control_number") is not None:
                    control_number = student_updates["control_number"].strip().upper()

                    existing_student = self.student_repository.get_by_control_number(
                        control_number
                    )

                    if existing_student is not None and existing_student.id != student.id:
                        raise control_number_already_exists()

                    student.control_number = control_number

                # Update the semester.
                if student_updates.get("semester") is not None:
                    student.semester = student_updates["semester"]

                # Validate and update the career.
                if student_updates.get("career_id") is not None:
                    career = self.career_repository.get_by_id(
                        student_updates["career_id"]
                    )

                    if career is None:
                        raise career_not_found()

                    student.career_id = career.id

                # Validate and update the modality.
                if student_updates.get("modality_id") is not None:
                    modality = self.modality_repository.get_by_id(
                        student_updates["modality_id"]
                    )

                    if modality is None:
                        raise modality_not_found()

                    student.modality_id = modality.id
                    
            # Update the teacher profile.
            if "teacher" in updates and updates["teacher"] is not None:
                teacher = self.teacher_repository.get_by_user_id(user.id)

                if teacher is None:
                    raise teacher_profile_not_found()

                teacher_updates = updates["teacher"]

                # Validate and normalize the fingerprint number.
                if teacher_updates.get("fingerprint_number") is not None:
                    fingerprint_number = (
                        teacher_updates["fingerprint_number"].strip()
                    )

                    existing_teacher = (
                        self.teacher_repository.get_by_fingerprint_number(
                            fingerprint_number
                        )
                    )

                    if (
                        existing_teacher is not None
                        and existing_teacher.id != teacher.id
                    ):
                        raise fingerprint_number_already_exists()

                    teacher.fingerprint_number = fingerprint_number

                # Validate and update the academy.
                if teacher_updates.get("academy_id") is not None:
                    career = self.career_repository.get_by_id(
                        teacher_updates["academy_id"]
                    )

                    if career is None:
                        raise career_not_found()

                    teacher.academy_id = career.id

            self.user_repository.update(user)

            self.db.commit()
            self.db.refresh(user)

            return UserResponseDTO.model_validate(user)

        except Exception:
            self.db.rollback()
            raise

    def delete(self, user_id: int) -> None:
        """Delete a user and its associated profile."""

        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise user_not_found()

        try:
            # Delete the associated student profile.
            if user.role == Role.STUDENT:
                student = self.student_repository.get_by_user_id(user.id)

                if student is not None:
                    self.student_repository.delete(student)

            # Delete the associated teacher profile.
            elif user.role == Role.TEACHER:
                teacher = self.teacher_repository.get_by_user_id(user.id)

                if teacher is not None:
                    self.teacher_repository.delete(teacher)

            # Delete the user.
            self.user_repository.delete(user)

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

    def get_filtered(self, filters: UserFilterDTO) -> UserPaginatedResponseDTO:
        """Retrieve filtered and paginated users."""

        # Calculate pagination values.
        skip = (filters.page - 1) * filters.per_page
        limit = filters.per_page

        # Retrieve filtered users and total count.
        users = self.user_repository.get_filtered(
            filters,
            skip,
            limit
        )

        total = self.user_repository.count_filtered(filters)

        # Calculate the total number of pages.
        pages = ceil(total / filters.per_page) if total > 0 else 0

        # Build the table response items.
        items = []

        for user in users:
            # Build the user's full name.
            full_name = " ".join(
                part for part in (
                    user.name,
                    user.last_name_paternal,
                    user.last_name_maternal
                )
                if part
            )

            profile_number = None
            academic_unit = None
            semester = None

            # Retrieve student profile information.
            if user.role == Role.STUDENT and user.student is not None:
                profile_number = user.student.control_number
                academic_unit = user.student.career.name
                semester = user.student.semester

            # Retrieve teacher profile information.
            elif user.role == Role.TEACHER and user.teacher is not None:
                profile_number = user.teacher.fingerprint_number
                academic_unit = user.teacher.academy.name

            items.append(
                UserTableResponseDTO(
                    id=user.id,
                    full_name=full_name,
                    email=user.email,
                    role=user.role,
                    profile_number=profile_number,
                    academic_unit=academic_unit,
                    semester=semester
                )
            )

        # Return the paginated response.
        return UserPaginatedResponseDTO(
            items=items,
            page=filters.page,
            per_page=filters.per_page,
            total=total,
            pages=pages,
            has_prev=filters.page > 1,
            has_next=filters.page < pages
        )

    def change_role(self, user_id: int, new_role: Role, student: StudentCreateDTO | None = None, teacher: TeacherCreateDTO | None = None) -> UserResponseDTO:
        """Change a user's role and manage its associated profile."""

        # Retrieve the user.
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise user_not_found()

        # Return the user if the role has not changed.
        if user.role == new_role:
            user = self.user_repository.get_by_id_with_profiles(user_id)
            return UserResponseDTO.model_validate(user)

        # Validate the profile data according to the new role.
        if new_role == Role.STUDENT:
            if student is None or teacher is not None:
                raise profile_not_allowed_for_role()

        elif new_role == Role.TEACHER:
            if teacher is None or student is not None:
                raise profile_not_allowed_for_role()

        elif new_role == Role.ADMIN:
            if student is not None or teacher is not None:
                raise profile_not_allowed_for_role()

        try:
            # Delete the previous student profile.
            if user.role == Role.STUDENT:
                old_student = self.student_repository.get_by_user_id(user.id)

                if old_student is not None:
                    self.student_repository.delete(old_student)

            # Delete the previous teacher profile.
            elif user.role == Role.TEACHER:
                old_teacher = self.teacher_repository.get_by_user_id(user.id)

                if old_teacher is not None:
                    self.teacher_repository.delete(old_teacher)

            # Create the new student profile.
            if new_role == Role.STUDENT:
                control_number = student.control_number.strip().upper()

                existing_student = (
                    self.student_repository.get_by_control_number(
                        control_number
                    )
                )

                if existing_student is not None:
                    raise control_number_already_exists()

                career = self.career_repository.get_by_id(student.career_id)

                if career is None:
                    raise career_not_found()

                modality = self.modality_repository.get_by_id(
                    student.modality_id
                )

                if modality is None:
                    raise modality_not_found()

                new_student = Student(
                    control_number=control_number,
                    semester=student.semester,
                    career_id=career.id,
                    modality_id=modality.id,
                    user_id=user.id
                )

                self.student_repository.create(new_student)

            # Create the new teacher profile.
            elif new_role == Role.TEACHER:
                fingerprint_number = teacher.fingerprint_number.strip()

                existing_teacher = (
                    self.teacher_repository.get_by_fingerprint_number(
                        fingerprint_number
                    )
                )

                if existing_teacher is not None:
                    raise fingerprint_number_already_exists()

                career = self.career_repository.get_by_id(
                    teacher.academy_id
                )

                if career is None:
                    raise career_not_found()

                new_teacher = Teacher(
                    fingerprint_number=fingerprint_number,
                    academy_id=career.id,
                    user_id=user.id
                )

                self.teacher_repository.create(new_teacher)

            # Update the user's role.
            user.role = new_role

            self.user_repository.update(user)

            self.db.commit()

            user = self.user_repository.get_by_id_with_profiles(user.id)

            return UserResponseDTO.model_validate(user)

        except Exception:
            self.db.rollback()
            raise