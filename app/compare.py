from app.normalization import normalize_text, normalize_grade, normalize_education_degree

def compare_personal_info(existing_profile, new_profile):

    old = existing_profile.personal_info
    new = new_profile.personal_info

    return {
        "name": {
            "old": old.name,
            "new": new.name,
            "changed": normalize_text(old.name) != normalize_text(new.name)
        },
        "email": {
            "old": old.email,
            "new": new.email,
            "changed": new.email is not None and normalize_text(old.email) != normalize_text(new.email)
        },
        "phone": {
            "old": old.phone,
            "new": new.phone,
            "changed": has_incoming_change(old.phone, new.phone)
        }
    }

def compare_summary(existing_profile, new_profile):

    old_summary = existing_profile.summary
    new_summary = new_profile.summary

    return {
        "old": old_summary,
        "new": new_summary,
        "changed": has_incoming_change(old_summary, new_summary)
    }

def compare_education(existing_profile, new_profile):

    result = diff_by_key(
    existing_profile.education,
    new_profile.education,
    lambda edu: (
        edu.institution,
        normalize_education_degree(
            edu.degree,
            edu.field_of_study
        ),
        edu.field_of_study
    )
)

    details = []

    for item in result["common"]:
        old = item["old"]
        new = item["new"]

        details.append({
            "institution": new["institution"],
            "degree": new["degree"],
            "field_of_study": new["field_of_study"],

            "graduation_year": {
                "old": old["graduation_year"],
                "new": new["graduation_year"],
                "changed": has_incoming_change(old["graduation_year"], new["graduation_year"])
            },

            "grade": {
                "old": old["grade"],
                "new": new["grade"],
                "changed": (
                    new["grade"] is not None
                    and normalize_grade(old["grade"]) != normalize_grade(new["grade"])
                )
            }
        })

    return {
        "new": result["new"],
        "missing": result["missing"],
        "common": result["common"],
        "details": details
    }

def compare_experience(existing_profile, new_profile):

    result = diff_by_key(
        existing_profile.experience,
        new_profile.experience,
        lambda exp: (exp.organisation, exp.role)
    )

    details = []

    for item in result["common"]:
        old = item["old"]
        new = item["new"]

        details.append({
            "organisation": new["organisation"],
            "role": new["role"],
            "duration": {
                "old": old["duration"],
                "new": new["duration"],
                "changed": has_incoming_change(old["duration"], new["duration"])
            },
            "description": compare_lists(
                old["description"],
                new["description"]
            )
        })

    return {
        "new": result["new"],
        "missing": result["missing"],
        "common": result["common"],
        "details": details
    }

def compare_skills(existing_profile, new_profile):

    existing_skills = [
        {
            "skill": skill,
            "category": category.category
        }
        for category in existing_profile.skills.categories
        for skill in category.skills
    ]

    new_skills = [
        {
            "skill": skill,
            "category": category.category
        }
        for category in new_profile.skills.categories
        for skill in category.skills
    ]

    return diff_by_key(
        existing_skills,
        new_skills,
        lambda item: item["skill"]
    )

def compare_project_details(existing_project, new_project):

    technology_diff = compare_lists(
        existing_project.technologies,
        new_project.technologies
    )
    
    description_diff = compare_lists(
        existing_project.description,
        new_project.description
    )

    github_changed = has_incoming_change(existing_project.github, new_project.github)
    live_changed = has_incoming_change(existing_project.live, new_project.live)

    return {
        "technologies": technology_diff,

        "descriptions": description_diff,

        "github": {
            "old": existing_project.github,
            "new": new_project.github,
            "changed": github_changed
        },

        "live": {
            "old": existing_project.live,
            "new": new_project.live,
            "changed": live_changed
        }
    }

def compare_projects(existing_profile, new_profile):

    result = diff_by_key(
        existing_profile.projects,
        new_profile.projects,
        lambda project: project.name
    )

    existing_map = {
        normalize_key(project.name): project
        for project in existing_profile.projects
    }

    new_map = {
        normalize_key(project.name): project
        for project in new_profile.projects
    }

    details = []

    for item in result["common"]:
        key = normalize_key(item["new"]["name"])

        details.append({
            "name": item["new"]["name"],
            "comparison": compare_project_details(
                existing_map[key],
                new_map[key]
            )
        })

    return {
        "new": result["new"],
        "missing": result["missing"],
        "common": result["common"],
        "details": details
    }

def compare_achievements(existing_profile, new_profile):

    result = diff_by_key(
        existing_profile.achievements,
        new_profile.achievements,
        lambda achievement: achievement.title
    )

    details = {}

    for item in result["common"]:
        old = item["old"]
        new = item["new"]

        details[new["title"]] = {
            "description": {
                "old": old["description"],
                "new": new["description"],
                "changed": has_incoming_change(old["description"], new["description"])
            },
            "date": {
                "old": old["date"],
                "new": new["date"],
                "changed":has_incoming_change(old["date"], new["date"])
            }
        }

    return {
        "new": result["new"],
        "missing": result["missing"],
        "common": result["common"],
        "details": details
    }

def compare_por(existing_profile, new_profile):

    result = diff_by_key(
        existing_profile.positions_of_responsibility,
        new_profile.positions_of_responsibility,
        lambda por: (por.role, por.organisation)
    )

    details = []

    for item in result["common"]:
        old = item["old"]
        new = item["new"]

        details.append({
            "role": new["role"],
            "organisation": new["organisation"],
            "duration": {
                "old": old["duration"],
                "new": new["duration"],
                "changed":has_incoming_change(old["duration"], new["duration"])
            },
            "description": compare_lists(
                old["description"],
                new["description"]
            )
        })

    return {
        "new": result["new"],
        "missing": result["missing"],
        "common": result["common"],
        "details": details
    }

def compare_extracurricular(existing_profile, new_profile):

    result = diff_by_key(
        existing_profile.extracurricular_activities,
        new_profile.extracurricular_activities,
        lambda activity: activity.title
    )

    details = {}

    for item in result["common"]:
        old = item["old"]
        new = item["new"]

        details[new["title"]] = {
            "organisation": {
                "old": old["organisation"],
                "new": new["organisation"],
                "changed": has_incoming_change(old["organisation"], new["organisation"])
            },
            "duration": {
                "old": old["duration"],
                "new": new["duration"],
                "changed": has_incoming_change(old["duration"], new["duration"])
            },
            "description": compare_lists(
                old["description"],
                new["description"]
            )
        }

    return {
        "new": result["new"],
        "missing": result["missing"],
        "common": result["common"],
        "details": details
    }

def compare_online_profiles(existing_profile, new_profile):

    result = diff_by_key(
        existing_profile.online_profiles.profiles,
        new_profile.online_profiles.profiles,
        lambda profile: profile.platform
    )

    details = {}

    for item in result["common"]:
        old = item["old"]
        new = item["new"]

        details[new["platform"]] = {
            "old": old["url"],
            "new": new["url"],
            "changed": old["url"] != new["url"]
        }

    return {
        "new": result["new"],
        "missing": result["missing"],
        "common": result["common"],
        "details": details
    }

def compare_coursework(existing_profile, new_profile):

    return diff_by_key(
        existing_profile.coursework,
        new_profile.coursework,
        lambda course: course
    )

def compare_profiles(existing_profile, new_profile):

    personal_info_result = compare_personal_info(existing_profile, new_profile)

    summary_result = compare_summary(existing_profile, new_profile)

    education_result = compare_education(existing_profile, new_profile)

    experience_result = compare_experience(existing_profile,new_profile)

    projects_result = compare_projects(existing_profile, new_profile)

    skills_result = compare_skills(existing_profile, new_profile)

    achievements_result = compare_achievements(existing_profile, new_profile)

    por_result= compare_por(existing_profile, new_profile)

    extracurricular_result = compare_extracurricular(existing_profile, new_profile)

    online_profiles_result = compare_online_profiles(existing_profile, new_profile)

    coursework_result = compare_coursework(existing_profile, new_profile)

    return {
        "personal_info": personal_info_result, 
        "summary": summary_result,
        "education": education_result,
        "experience": experience_result,
        "projects": projects_result,
        "skills": skills_result,
        "achievements": achievements_result,
        "por": por_result,
        "extracurricular" : extracurricular_result,
        "online_profiles": online_profiles_result,
        "coursework": coursework_result
    }

def normalize_key(key):
    if isinstance(key, tuple):
        return tuple(
            normalize_text(part) if isinstance(part, str) else part
            for part in key
        )

    if isinstance(key, str):
        return normalize_text(key)

    return key

def serialize_item(item):
    if hasattr(item, "model_dump"):
        return item.model_dump(mode="json")

    return item

def compare_lists(old_list, new_list):

    old_map = {
        normalize_text(item): item
        for item in old_list
    }

    new_map = {
        normalize_text(item): item
        for item in new_list
    }

    return {
        "new": [
            item for key, item in new_map.items()
            if key not in old_map
        ],

        "missing": [],

        "common": [
            item for key, item in new_map.items()
            if key in old_map
        ]
    }

def diff_by_key(existing_items, new_items, key_func):

    existing_map = {
        normalize_key(key_func(item)): item
        for item in existing_items
    }

    new_map = {
        normalize_key(key_func(item)): item
        for item in new_items
    }

    new_items_result = [
        serialize_item(item)
        for key, item in new_map.items()
        if key not in existing_map
    ]

    common_items_result = [
        {
            "old": serialize_item(existing_map[key]),
            "new": serialize_item(item)
        }
        for key, item in new_map.items()
        if key in existing_map
    ]

    return {
        "new": new_items_result,
        "missing": [],
        "common": common_items_result
    }

def has_incoming_change(old, new):
    return new is not None and old != new

