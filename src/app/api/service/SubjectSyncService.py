from sqlalchemy.orm import Session
from app.api.dto.SubtopicDTO import SubtopicCreateDTO, SubtopicUpdateDTO
from app.api.dto.UnitDTO import UnitCreateDTO, UnitUpdateDTO
from app.api.exception.CareerException import career_not_found, careers_not_allowed_for_common_core, careers_required
from app.api.exception.InformationSourceException import information_source_not_found
from app.api.exception.SubtopicException import duplicate_subtopic_ids, subtopic_not_found, subtopic_number_already_exists
from app.api.exception.UnitException import duplicate_unit_ids, unit_not_found, unit_number_already_exists
from app.api.model.Subject import Subject
from app.api.model.Subtopic import Subtopic
from app.api.model.Unit import Unit
from app.api.repository.CareerRepository import CareerRepository
from app.api.repository.InformationSourceRepository import InformationSourceRepository
from app.api.repository.SubtopicRepository import SubtopicRepository
from app.api.repository.UnitRepository import UnitRepository

class SubjectSyncService:
    """Service responsible for synchronizing subject relationships."""

    def __init__(
        self,
        db: Session,
        unit_repository: UnitRepository,
        subtopic_repository: SubtopicRepository,
        information_source_repository: InformationSourceRepository,
        career_repository: CareerRepository
    ):
        self.db = db
        self.unit_repository = unit_repository
        self.subtopic_repository = subtopic_repository
        self.information_source_repository = information_source_repository
        self.career_repository = career_repository
        
    def validate_careers(self, career_ids: list[int], is_common_core: bool) -> None:
        """Validate career existence and subject career association rules."""
        
        # Validate common core subject rules.
        if is_common_core:
            if career_ids:
                raise careers_not_allowed_for_common_core()
            return

        # Require at least one career for non-common core subjects.
        if not career_ids:
            raise careers_required()

        # Retrieve the requested careers.
        careers = self.career_repository.get_by_ids(career_ids)

        # Check whether all requested careers exist.
        if len(careers) != len(career_ids):
            raise career_not_found()
    
    def sync_careers(self, subject: Subject, career_ids: list[int]) -> None:
        """Synchronize the careers associated with an academic subject."""
        
        # Retrieve the selected careers.
        careers = self.career_repository.get_by_ids(career_ids)

        # Replace the existing career associations.
        subject.careers = careers
        
    def _sync_subtopics(self, unit: Unit, subtopics: list[SubtopicCreateDTO | SubtopicUpdateDTO]) -> None:
        """Create, update, and delete the subtopics associated with a unit."""
        
        # Retrieve the existing subtopics associated with the unit.
        existing_subtopics = {
            subtopic.id: subtopic
            for subtopic in unit.subtopics
        }

        # Identify the IDs of the subtopics submitted for updating.
        submitted_ids = [
            subtopic.id
            for subtopic in subtopics
            if isinstance(subtopic, SubtopicUpdateDTO)
        ]

        # Check for duplicate subtopic IDs.
        if len(submitted_ids) != len(set(submitted_ids)):
            raise duplicate_subtopic_ids()

        # Check that all submitted subtopic IDs belong to the unit.
        if any(subtopic_id not in existing_subtopics for subtopic_id in submitted_ids):
            raise subtopic_not_found()

        # Identify the subtopics that must be deleted.
        subtopics_to_delete = [
            subtopic
            for subtopic_id, subtopic in existing_subtopics.items()
            if subtopic_id not in submitted_ids
        ]

        # Delete subtopics that were not submitted.
        for subtopic in subtopics_to_delete:
            self.subtopic_repository.delete(subtopic)

        self.db.flush()

        # Preserve the original numbers of the existing subtopics.
        original_numbers = {
            subtopic_id: subtopic.number
            for subtopic_id, subtopic in existing_subtopics.items()
            if subtopic_id in submitted_ids
        }

        # Calculate the final subtopic numbers.
        final_numbers = []

        for subtopic_data in subtopics:
            if isinstance(subtopic_data, SubtopicCreateDTO):
                final_numbers.append(subtopic_data.number)
            else:
                final_numbers.append(
                    subtopic_data.number
                    if subtopic_data.number is not None
                    else original_numbers[subtopic_data.id]
                )

        # Check for duplicate subtopic numbers.
        if len(final_numbers) != len(set(final_numbers)):
            raise subtopic_number_already_exists()

        # Assign temporary numbers to existing subtopics to avoid unique constraint conflicts.
        retained_subtopics = [
            existing_subtopics[subtopic_id]
            for subtopic_id in submitted_ids
        ]

        if retained_subtopics:
            existing_numbers = {
                subtopic.number
                for subtopic in existing_subtopics.values()
            }

            temporary_index = 1

            for subtopic in retained_subtopics:
                temporary_number = f"__TEMP__{temporary_index}"

                while temporary_number in existing_numbers:
                    temporary_index += 1
                    temporary_number = f"__TEMP__{temporary_index}"

                subtopic.number = temporary_number
                existing_numbers.add(temporary_number)
                temporary_index += 1

            self.db.flush()

        # Create or update the submitted subtopics.
        for subtopic_data in subtopics:

            # Create a new subtopic.
            if isinstance(subtopic_data, SubtopicCreateDTO):
                subtopic = Subtopic(
                    number=subtopic_data.number,
                    title=subtopic_data.title.strip(),
                    unit_id=unit.id
                )

                self.subtopic_repository.create(subtopic)

            # Update an existing subtopic.
            else:
                subtopic = existing_subtopics[subtopic_data.id]

                subtopic.number = (
                    subtopic_data.number
                    if subtopic_data.number is not None
                    else original_numbers[subtopic_data.id]
                )

                if subtopic_data.title is not None:
                    subtopic.title = subtopic_data.title.strip()

        # Flush the pending changes.
        self.db.flush()
        
    def _sync_information_sources(self, unit: Unit, information_source_ids: list[int]) -> None:
        """Synchronize the information sources associated with a unit."""
        
        # Retrieve the information sources by their IDs.
        information_sources = self.information_source_repository.get_by_ids(
            information_source_ids
        )

        # Check that all submitted information sources exist.
        if len(information_sources) != len(information_source_ids):
            raise information_source_not_found()

        # Synchronize the information sources associated with the unit.
        unit.information_sources = information_sources

        # Flush the pending changes.
        self.db.flush()
    
    def sync_units(self, subject: Subject, units: list[UnitCreateDTO | UnitUpdateDTO]) -> None:
        """Create, update, and delete the units associated with a subject."""
        
        # Retrieve the existing units associated with the subject.
        existing_units = {
            unit.id: unit
            for unit in subject.units
        }

        # Identify the IDs of the units submitted for updating.
        submitted_ids = [
            unit.id
            for unit in units
            if isinstance(unit, UnitUpdateDTO)
        ]

        # Check for duplicate unit IDs.
        if len(submitted_ids) != len(set(submitted_ids)):
            raise duplicate_unit_ids()

        # Check that all submitted unit IDs belong to the subject.
        if any(unit_id not in existing_units for unit_id in submitted_ids):
            raise unit_not_found()

        # Identify the units that must be deleted.
        units_to_delete = [
            unit
            for unit_id, unit in existing_units.items()
            if unit_id not in submitted_ids
        ]

        # Delete units that were not submitted.
        for unit in units_to_delete:
            self.unit_repository.delete(unit)

        self.db.flush()

        # Preserve the original numbers of the existing units.
        original_numbers = {
            unit_id: unit.number
            for unit_id, unit in existing_units.items()
            if unit_id in submitted_ids
        }

        # Calculate the final unit numbers.
        final_numbers = []

        for unit_data in units:
            if isinstance(unit_data, UnitCreateDTO):
                final_numbers.append(unit_data.number)
            else:
                final_numbers.append(
                    unit_data.number
                    if unit_data.number is not None
                    else original_numbers[unit_data.id]
                )

        # Check for duplicate unit numbers.
        if len(final_numbers) != len(set(final_numbers)):
            raise unit_number_already_exists()

        # Assign temporary numbers to existing units to avoid unique constraint conflicts.
        retained_units = [
            existing_units[unit_id]
            for unit_id in submitted_ids
        ]

        if retained_units:
            max_number = max(
                max(unit.number for unit in retained_units),
                max(final_numbers, default=0)
            )

            temporary_number = max_number + len(retained_units) + 1

            for index, unit in enumerate(retained_units):
                unit.number = temporary_number + index

            self.db.flush()

        # Create or update the submitted units.
        for unit_data in units:

            # Create a new unit.
            if isinstance(unit_data, UnitCreateDTO):
                unit = Unit(
                    number=unit_data.number,
                    name=unit_data.name.strip(),
                    generic_competences=unit_data.generic_competences.strip(),
                    subject_id=subject.id
                )

                self.unit_repository.create(unit)

                # Synchronize the new unit's subtopics.
                self._sync_subtopics(unit, unit_data.subtopics)

                # Synchronize the new unit's information sources.
                self._sync_information_sources(
                    unit,
                    unit_data.information_source_ids
                )

            # Update an existing unit.
            else:
                unit = existing_units[unit_data.id]

                unit.number = (
                    unit_data.number
                    if unit_data.number is not None
                    else original_numbers[unit_data.id]
                )

                if unit_data.name is not None:
                    unit.name = unit_data.name.strip()

                if unit_data.generic_competences is not None:
                    unit.generic_competences = unit_data.generic_competences.strip()

                # Synchronize subtopics only when they were submitted.
                if unit_data.subtopics is not None:
                    self._sync_subtopics(unit, unit_data.subtopics)

                # Synchronize information sources only when they were submitted.
                if unit_data.information_source_ids is not None:
                    self._sync_information_sources(
                        unit,
                        unit_data.information_source_ids
                    )

        # Flush the pending changes.
        self.db.flush()