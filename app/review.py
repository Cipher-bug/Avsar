from app.models import ProfileChange, ProfileReview

def add_list_changes(review, section, comparison):
    for item in comparison["new"]:
        review.changes.append(
            ProfileChange(
                section=section,
                change_type="new",
                new_value=item
            )
        )

    for item in comparison["missing"]:
        review.changes.append(
            ProfileChange(
                section=section,
                change_type="missing",
                old_value=item
            )
        )

def add_modified_change(review, section, old_value, new_value):
    review.changes.append(
        ProfileChange(
            section=section,
            change_type="modified",
            old_value=old_value,
            new_value=new_value
        )
    )

def add_education_changes(review, comparison):
    for item in comparison["education"]["details"]:
        for field in ["graduation_year", "grade"]:
            values = item[field]

            if values["changed"]:
                add_modified_change(
                    review,
                    f"education.{field}",
                    {
                        "institution": item["institution"],
                        "degree": item["degree"],
                        "field_of_study": item["field_of_study"],
                        "value": values["old"]
                    },
                    {
                        "institution": item["institution"],
                        "degree": item["degree"],
                        "field_of_study": item["field_of_study"],
                        "value": values["new"]
                    }
                )

def add_experience_changes(review, comparison):
    for item in comparison["experience"]["details"]:

        # Check duration changes
        duration = item["duration"]

        if duration["changed"]:
            add_modified_change(
                review,
                "experience.duration",
                {
                    "organisation": item["organisation"],
                    "role": item["role"],
                    "value": duration["old"]
                },
                {
                    "organisation": item["organisation"],
                    "role": item["role"],
                    "value": duration["new"]
                }
            )

        # Check new and missing description bullets
        description = item["description"]

        for value in description["new"]:
            review.changes.append(
                ProfileChange(
                    section="experience.description",
                    change_type="new",
                    new_value={
                        "organisation": item["organisation"],
                        "role": item["role"],
                        "value": value
                    }
                )
            )

        for value in description["missing"]:
            review.changes.append(
                ProfileChange(
                    section="experience.description",
                    change_type="missing",
                    old_value={
                        "organisation": item["organisation"],
                        "role": item["role"],
                        "value": value
                    }
                )
            )

def add_project_changes(review, comparison):
    for item in comparison["projects"]["details"]:
        project_name = item["name"]
        details = item["comparison"]

        # Check technologies and descriptions
        for field in ["technologies", "descriptions"]:
            for value in details[field]["new"]:
                review.changes.append(
                    ProfileChange(
                        section=f"projects.{field}",
                        change_type="new",
                        new_value={
                            "project": project_name,
                            "value": value
                        }
                    )
                )

            for value in details[field]["missing"]:
                review.changes.append(
                    ProfileChange(
                        section=f"projects.{field}",
                        change_type="missing",
                        old_value={
                            "project": project_name,
                            "value": value
                        }
                    )
                )

        # Check GitHub and live URLs
        for field in ["github", "live"]:
            values = details[field]

            if values["changed"]:
                add_modified_change(
                    review,
                    f"projects.{field}",
                    {
                        "project": project_name,
                        "value": values["old"]
                    },
                    {
                        "project": project_name,
                        "value": values["new"]
                    }
                )

def add_achievement_changes(review, comparison):
    for title, details in comparison["achievements"]["details"].items():

        for field in ["description", "date"]:
            values = details[field]

            if values["changed"]:
                add_modified_change(
                    review,
                    f"achievements.{field}",
                    {
                        "title": title,
                        "value": values["old"]
                    },
                    {
                        "title": title,
                        "value": values["new"]
                    }
                )

def add_por_changes(review, comparison):
    for item in comparison["por"]["details"]:

        role = item["role"]
        organisation = item["organisation"]

        # Check duration
        duration = item["duration"]

        if duration["changed"]:
            add_modified_change(
                review,
                "por.duration",
                {
                    "role": role,
                    "organisation": organisation,
                    "value": duration["old"]
                },
                {
                    "role": role,
                    "organisation": organisation,
                    "value": duration["new"]
                }
            )

        # Check description
        description = item["description"]

        for value in description["new"]:
            review.changes.append(
                ProfileChange(
                    section="por.description",
                    change_type="new",
                    new_value={
                        "role": role,
                        "organisation": organisation,
                        "value": value
                    }
                )
            )

        for value in description["missing"]:
            review.changes.append(
                ProfileChange(
                    section="por.description",
                    change_type="missing",
                    old_value={
                        "role": role,
                        "organisation": organisation,
                        "value": value
                    }
                )
            )

def add_extracurricular_changes(review, comparison):
    for title, details in comparison["extracurricular"]["details"].items():

        # Check organisation and duration
        for field in ["organisation", "duration"]:
            values = details[field]

            if values["changed"]:
                add_modified_change(
                    review,
                    f"extracurricular.{field}",
                    {
                        "title": title,
                        "value": values["old"]
                    },
                    {
                        "title": title,
                        "value": values["new"]
                    }
                )

        # Check description
        description = details["description"]

        for value in description["new"]:
            review.changes.append(
                ProfileChange(
                    section="extracurricular.description",
                    change_type="new",
                    new_value={
                        "title": title,
                        "value": value
                    }
                )
            )

        for value in description["missing"]:
            review.changes.append(
                ProfileChange(
                    section="extracurricular.description",
                    change_type="missing",
                    old_value={
                        "title": title,
                        "value": value
                    }
                )
            )

def add_online_profile_changes(review, comparison):
    for platform, values in comparison["online_profiles"]["details"].items():

        if values["changed"]:
            add_modified_change(
                review,
                "online_profiles.url",
                {
                    "platform": platform,
                    "value": values["old"]
                },
                {
                    "platform": platform,
                    "value": values["new"]
                }
            )

def generate_review(comparison):
    review = ProfileReview()

    list_sections = [
        "education",
        "experience",
        "projects",
        "skills",
        "achievements",
        "por",
        "extracurricular",
        "online_profiles",
        "coursework"
    ]

    for section in list_sections:
        add_list_changes(
            review,
            section,
            comparison[section]
        )

    personal_info = comparison["personal_info"]

    for field, values in personal_info.items():
        if values["changed"]:
            add_modified_change(
                review,
                f"personal_info.{field}",
                values["old"],
                values["new"]
            )

    summary = comparison["summary"]

    if summary["changed"]:
        add_modified_change(
            review,
            "summary",
            summary["old"],
            summary["new"]
        )

    add_education_changes(review, comparison)
    add_experience_changes(review, comparison)
    add_project_changes(review, comparison)
    add_achievement_changes(review, comparison)
    add_por_changes(review, comparison)
    add_extracurricular_changes(review, comparison)
    add_online_profile_changes(review, comparison)

    return review

