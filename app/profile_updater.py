from app.models import (
    Education,
    Experience,
    SkillCategory,
    Project,
    Achievement,
    PositionOfResponsibility,
    ExtracurricularActivity,
    OnlineProfile
)
from app.normalization import normalize_text, normalize_education_degree

def apply_personal_info_changes(profile, review):
    for change in review.changes:
        if change.decision != "approved":
            continue

        if not change.section.startswith("personal_info."):
            continue

        field = change.section.split(".", 1)[1]

        if field in ["name", "email", "phone"]:
            if change.new_value is not None:
                setattr(
                    profile.personal_info,
                    field,
                    change.new_value
                )


def apply_summary_changes(profile, review):
    for change in review.changes:
        if(
            change.decision == "approved"
            and change.section == "summary"
        ):
            if change.new_value is not None:
                profile.summary = change.new_value


def apply_skills_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section != "skills":
            continue

        if change.change_type == "new":
            skill = change.new_value["skill"]
            category_name = change.new_value["category"]

            category = next(
                (
                    category for category in profile.skills.categories
                    if normalize_text(category.category) == normalize_text(category_name)
                ),
                None
            )

            if category is None:
                category = SkillCategory(
                    category=category_name,
                    skills=[]
                )
                profile.skills.categories.append(category)

            if not any(
                normalize_text(existing_skill) == normalize_text(skill)
                for existing_skill in category.skills
            ):
                category.skills.append(skill)

        elif change.change_type == "missing":
            skill = change.old_value["skill"]
            category_name = change.old_value["category"]

            for category in profile.skills.categories:
                if normalize_text(category.category) == normalize_text(category_name):

                    category.skills = [
                        existing_skill
                        for existing_skill in category.skills
                        if normalize_text(existing_skill) != normalize_text(skill)
                    ]

                    if not category.skills:
                        profile.skills.categories.remove(category)

                    break


def apply_education_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section == "education":

            if change.change_type == "new":
                profile.education.append(
                    Education.model_validate(change.new_value)
                )

            elif change.change_type == "missing":
                old = change.old_value

                profile.education = [
                    item for item in profile.education
                    if not (
                        normalize_text(item.institution) == normalize_text(old["institution"])
                        and normalize_education_degree(item.degree, item.field_of_study)== 
                        normalize_education_degree( old["degree"], old["field_of_study"])
                        and normalize_text(item.field_of_study) == normalize_text(old["field_of_study"])
                    )
                ]

        elif change.section in [
            "education.graduation_year",
            "education.grade"
        ]:
            old = change.old_value
            new = change.new_value

            for item in profile.education:
                if (
                    normalize_text(item.institution) == normalize_text(old["institution"])
                    and normalize_education_degree(item.degree, item.field_of_study)== 
                    normalize_education_degree( old["degree"], old["field_of_study"])
                    and normalize_text(item.field_of_study) == normalize_text(old["field_of_study"])
                ):
                    # Don't erase existing data from an empty extraction.
                    if new["value"] is not None:
                        field = change.section.split(".")[1]
                        setattr(item, field, new["value"])

                    break


def apply_project_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section == "projects":

            if change.change_type == "new":
                incoming_project = Project.model_validate(change.new_value)

                existing_project = next(
                    (
                        item for item in profile.projects
                        if normalize_text(item.name) == normalize_text(incoming_project.name)
                    ),
                    None
                )

                if existing_project is None:
                    profile.projects.append(incoming_project)

                else:
                    for technology in incoming_project.technologies:
                        if not any(
                            normalize_text(existing) == normalize_text(technology)
                            for existing in existing_project.technologies
                        ):
                            existing_project.technologies.append(technology)

                    for description in incoming_project.description:
                        if description not in existing_project.description:
                            existing_project.description.append(description)

                    if incoming_project.github is not None:
                        existing_project.github = incoming_project.github

                    if incoming_project.live is not None:
                        existing_project.live = incoming_project.live

            elif change.change_type == "missing":
                project_name = change.old_value["name"]

                profile.projects = [
                    project for project in profile.projects
                    if normalize_text(project.name) != normalize_text(project_name)
                ]

            continue

        if not change.section.startswith("projects."):
            continue

        old = change.old_value
        new = change.new_value

        project_name = (
            new["project"] if new else old["project"]
        )

        project = next(
            (
                item for item in profile.projects
                if normalize_text(item.name) == normalize_text(project_name)
            ),
            None
        )

        if project is None:
            continue

        field = change.section.split(".")[1]

        if field in ["technologies", "descriptions"]:

            attribute = (
                "description" if field == "descriptions"
                else "technologies"
            )

            value = (
                new["value"] if new
                else old["value"]
            )

            values = getattr(project, attribute)

            if change.change_type == "new":
                if value not in values:
                    values.append(value)

            elif change.change_type == "missing":
                if value in values:
                    values.remove(value)

        elif field in ["github", "live"]:
            if change.change_type == "modified":
                if new["value"] is not None:
                    setattr(project, field, new["value"])


def apply_experience_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        # Add or remove complete experience entries
        if change.section == "experience":

            if change.change_type == "new":
                profile.experience.append(
                    Experience.model_validate(change.new_value)
                )

            elif change.change_type == "missing":
                old = change.old_value

                profile.experience = [
                    item for item in profile.experience
                    if not (
                        normalize_text(item.organisation) == normalize_text(old["organisation"])
                        and normalize_text(item.role) == normalize_text(old["role"])
                    )
                ]

            continue

        if not change.section.startswith("experience."):
            continue

        old = change.old_value
        new = change.new_value

        data = new if new is not None else old

        experience = next(
            (
                item for item in profile.experience
                if (
                    normalize_text(item.organisation) == normalize_text(data["organisation"])
                    and normalize_text(item.role) == normalize_text(data["role"])
                )
            ),
            None
        )

        if experience is None:
            continue

        field = change.section.split(".")[1]

        # Update duration
        if field == "duration":
            if change.change_type == "modified":
                if new["value"] is not None:
                    experience.duration = new["value"]

        # Add or remove description bullets
        elif field == "description":
            value = data["value"]

            if change.change_type == "new":
                if value not in experience.description:
                    experience.description.append(value)

            elif change.change_type == "missing":
                if value in experience.description:
                    experience.description.remove(value)


def apply_por_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section == "por":

            if change.change_type == "new":
                profile.positions_of_responsibility.append(
                    PositionOfResponsibility.model_validate(
                        change.new_value
                    )
                )

            elif change.change_type == "missing":
                old = change.old_value

                profile.positions_of_responsibility = [
                    item
                    for item in profile.positions_of_responsibility
                    if not (
                        normalize_text(item.role) == normalize_text(old["role"])
                        and normalize_text(item.organisation) == normalize_text(old["organisation"])
                    )
                ]

            continue

        if not change.section.startswith("por."):
            continue

        old = change.old_value
        new = change.new_value
        data = new if new is not None else old

        position = next(
            (
                item
                for item in profile.positions_of_responsibility
                if (
                    normalize_text(item.role) == normalize_text(data["role"])
                    and normalize_text(item.organisation) == normalize_text(data["organisation"])
                )
            ),
            None
        )

        if position is None:
            continue

        field = change.section.split(".")[1]

        if field == "duration":
            if change.change_type == "modified":
                if new["value"] is not None:
                    position.duration = new["value"]

        elif field == "description":
            value = data["value"]

            if change.change_type == "new":
                if value not in position.description:
                    position.description.append(value)

            elif change.change_type == "missing":
                if value in position.description:
                    position.description.remove(value)


def apply_achievement_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section == "achievements":

            if change.change_type == "new":
                profile.achievements.append(
                    Achievement.model_validate(change.new_value)
                )

            elif change.change_type == "missing":
                old = change.old_value

                profile.achievements = [
                    item for item in profile.achievements
                    if normalize_text(item.title) != normalize_text(old["title"])
                ]

            continue

        if not change.section.startswith("achievements."):
            continue

        old = change.old_value
        new = change.new_value

        title = new["title"] if new else old["title"]

        achievement = next(
            (
                item for item in profile.achievements
                if normalize_text(item.title) == normalize_text(title)
            ),
            None
        )

        if achievement is None:
            continue

        field = change.section.split(".")[1]

        if field in ["description", "date"]:
            if new["value"] is not None:
                setattr(achievement, field, new["value"])


def apply_extracurricular_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section == "extracurricular":

            if change.change_type == "new":
                profile.extracurricular_activities.append(
                    ExtracurricularActivity.model_validate(
                        change.new_value
                    )
                )

            elif change.change_type == "missing":
                old = change.old_value

                profile.extracurricular_activities = [
                    item
                    for item in profile.extracurricular_activities
                    if normalize_text(item.title) != normalize_text(old["title"])
                ]

            continue

        if not change.section.startswith("extracurricular."):
            continue

        old = change.old_value
        new = change.new_value
        data = new if new is not None else old

        activity = next(
            (
                item
                for item in profile.extracurricular_activities
                if normalize_text(item.title) == normalize_text(data["title"])
            ),
            None
        )

        if activity is None:
            continue

        field = change.section.split(".")[1]

        if field in ["organisation", "duration"]:
            if change.change_type == "modified":
                if new["value"] is not None:
                    setattr(activity, field, new["value"])

        elif field == "description":
            value = data["value"]

            if change.change_type == "new":
                if value not in activity.description:
                    activity.description.append(value)

            elif change.change_type == "missing":
                if value in activity.description:
                    activity.description.remove(value)


def apply_online_profile_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section == "online_profiles":

            if change.change_type == "new":
                profile.online_profiles.profiles.append(
                    OnlineProfile.model_validate(change.new_value)
                )

            elif change.change_type == "missing":
                platform = change.old_value["platform"]

                profile.online_profiles.profiles = [
                    item
                    for item in profile.online_profiles.profiles
                    if normalize_text(item.platform) != normalize_text(platform)
                ]

            continue

        if change.section == "online_profiles.url":
            old = change.old_value
            new = change.new_value

            platform = new["platform"]

            online_profile = next(
                (
                    item
                    for item in profile.online_profiles.profiles
                    if normalize_text(item.platform) == normalize_text(platform)
                ),
                None
            )

            if online_profile and change.change_type == "modified":
                if new["value"] is not None:
                    online_profile.url = new["value"]


def apply_coursework_changes(profile, review):
    for change in review.changes:

        if change.decision != "approved":
            continue

        if change.section != "coursework":
            continue

        if change.change_type == "new":
            if not any(
                normalize_text(existing) == normalize_text(change.new_value)
                for existing in profile.coursework
            ):
                profile.coursework.append(change.new_value)

        elif change.change_type == "missing":
            profile.coursework = [
                existing
                for existing in profile.coursework
                if normalize_text(existing) != normalize_text(change.old_value)
            ]


def apply_approved_changes(profile, review):
    updated_profile = profile.model_copy(deep=True)

    apply_personal_info_changes(updated_profile, review)
    apply_summary_changes(updated_profile, review)
    apply_skills_changes(updated_profile, review)
    apply_education_changes(updated_profile, review)
    apply_project_changes(updated_profile, review)
    apply_experience_changes(updated_profile, review)
    apply_por_changes(updated_profile, review)
    apply_achievement_changes(updated_profile, review)
    apply_extracurricular_changes(updated_profile, review)
    apply_online_profile_changes(updated_profile, review)
    apply_coursework_changes(updated_profile, review)

    return updated_profile


