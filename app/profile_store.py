import json
from pathlib import Path
from app.models import UserProfile


def save_profile(profile: UserProfile, file_path: str):

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    profile_data = profile.model_dump(mode="json")

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            profile_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Profile saved successfully at: {path}")

def load_profile(file_path: str) -> UserProfile:
    path = Path(file_path)

    with open(path, "r", encoding="utf-8") as file:
        profile_data = json.load(file)

    return UserProfile.model_validate(profile_data)

def compare_personal_info(existing_profile, new_profile):

    old = existing_profile.personal_info
    new = new_profile.personal_info

    return {
        "name": {
            "old": old.name,
            "new": new.name,
            "changed": old.name != new.name
        },
        "email": {
            "old": old.email,
            "new": new.email,
            "changed": old.email != new.email
        },
        "phone": {
            "old": old.phone,
            "new": new.phone,
            "changed": old.phone != new.phone
        }
    }

def compare_summary(existing_profile, new_profile):

    old_summary = existing_profile.summary
    new_summary = new_profile.summary

    return {
        "old": old_summary,
        "new": new_summary,
        "changed": old_summary != new_summary
    }

def compare_education(existing_profile, new_profile):

    existing_education = {
        (edu.institution, edu.degree, edu.field_of_study)
        for edu in existing_profile.education
    }

    new_education = {
        (edu.institution, edu.degree, edu.field_of_study)
        for edu in new_profile.education
    }
    new_entries = new_education - existing_education
    missing_entries = existing_education - new_education
    common_entries = existing_education & new_education

    existing_education_map = {
        (edu.institution, edu.degree, edu.field_of_study): edu
        for edu in existing_profile.education
    }

    new_education_map = {
        (edu.institution, edu.degree, edu.field_of_study): edu
        for edu in new_profile.education
    }

    education_details = {}

    for key in common_entries:
        existing_edu = existing_education_map[key]
        new_edu = new_education_map[key]

        education_details[key] = {
            "old_year": existing_edu.graduation_year,
            "new_year": new_edu.graduation_year,
            "year_changed": existing_edu.graduation_year != new_edu.graduation_year,

            "old_grade": existing_edu.grade,
            "new_grade": new_edu.grade,
            "grade_changed": existing_edu.grade != new_edu.grade
        }

    return {
        "new": new_entries,
        "missing": missing_entries,
        "common": common_entries,
        "details": education_details
    }


def compare_experience(existing_profile, new_profile):

    existing_experience = {
        (exp.organisation, exp.role)
        for exp in existing_profile.experience
    }

    new_experience = {
        (exp.organisation, exp.role)
        for exp in new_profile.experience
    }

    new_entries = new_experience - existing_experience
    missing_entries = existing_experience - new_experience
    common_entries = existing_experience & new_experience

    existing_experience_map = {
        (exp.organisation, exp.role): exp
        for exp in existing_profile.experience
    }

    new_experience_map = {
        (exp.organisation, exp.role): exp
        for exp in new_profile.experience
    }

    experience_details = {}

    for key in common_entries:
        existing_exp = existing_experience_map[key]
        new_exp = new_experience_map[key]

        experience_details[key] = {
            "duration": {
                "old": existing_exp.duration,
                "new": new_exp.duration,
                "changed": existing_exp.duration != new_exp.duration
            },
            "description": {
                "new": set(new_exp.description) - set(existing_exp.description),
                "missing": set(existing_exp.description) - set(new_exp.description),
                "common": set(existing_exp.description) & set(new_exp.description)
            }
        }

    return {
        "new": new_entries,
        "missing": missing_entries,
        "common": common_entries,
        "details": experience_details
    }

def compare_skills(existing_profile, new_profile):

    existing_skills = {
        skill
        for category in existing_profile.skills.categories
        for skill in category.skills
    }

    new_skills = {
        skill
        for category in new_profile.skills.categories
        for skill in category.skills
    }

    new_additions = new_skills - existing_skills
    missing_skills = existing_skills - new_skills
    common_skills = existing_skills & new_skills

    return {
        "new": new_additions,
        "missing": missing_skills,
        "common": common_skills
    }

def compare_project_details(existing_project, new_project):

    existing_tech = set(existing_project.technologies)
    new_tech = set(new_project.technologies)

    added = new_tech - existing_tech
    removed = existing_tech - new_tech
    common = existing_tech & new_tech
    

    existing_desc = set(existing_project.description)
    new_desc = set(new_project.description)

    added_desc = new_desc - existing_desc
    removed_desc = existing_desc - new_desc
    common_desc = existing_desc & new_desc

    github_changed = existing_project.github != new_project.github
    live_changed = existing_project.live != new_project.live

    return {
        "technologies": {
            "new": added,
            "missing": removed,
            "common": common
        },
        "descriptions": {
            "new": added_desc,
            "missing": removed_desc,
            "common": common_desc
        },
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

    existing_projects = {
        project.name
        for project in existing_profile.projects
    }

    new_projects = {
        project.name
        for project in new_profile.projects
    }

    new_entries = new_projects - existing_projects
    missing_entries = existing_projects - new_projects
    common_entries = existing_projects & new_projects

    existing_map = {
        project.name: project
        for project in existing_profile.projects
    }

    new_map = {
        project.name: project
        for project in new_profile.projects
    }

    details = {}

    for name in common_entries:
        details[name] = compare_project_details(
            existing_map[name],
            new_map[name]
        )

    return {
        "new": new_entries,
        "missing": missing_entries,
        "common": common_entries,
        "details": details
    }


def compare_achievements(existing_profile, new_profile):

    existing_achievements = {
        achievement.title
        for achievement in existing_profile.achievements
    }

    new_achievements = {
        achievement.title
        for achievement in new_profile.achievements
    }
    new_entries = new_achievements - existing_achievements
    missing_entries = existing_achievements - new_achievements
    common_entries = existing_achievements & new_achievements

    existing_map = {
        achievement.title: achievement
        for achievement in existing_profile.achievements
    }

    new_map = {
        achievement.title: achievement
        for achievement in new_profile.achievements
    }

    details = {}

    for title in common_entries:

        old = existing_map[title]
        new = new_map[title]

        details[title] = {
            "description": {
                "old": old.description,
                "new": new.description,
                "changed": old.description != new.description
            },

            "date": {
                "old": old.date,
                "new": new.date,
                "changed": old.date != new.date
            }
        }

    return {
        "new": new_entries,
        "missing": missing_entries,
        "common": common_entries,
        "details": details
    }

def compare_por(existing_profile, new_profile):

    existing_por = {
        (por.role, por.organisation)
        for por in existing_profile.positions_of_responsibility
    }

    new_por = {
        (por.role, por.organisation)
        for por in new_profile.positions_of_responsibility
    }

    new_entries = new_por - existing_por
    missing_entries = existing_por - new_por
    common_entries = existing_por & new_por

    existing_map = {
        (por.role, por.organisation): por
        for por in existing_profile.positions_of_responsibility
    }

    new_map = {
        (por.role, por.organisation): por
        for por in new_profile.positions_of_responsibility
    }

    details = {}

    for key in common_entries:

        old = existing_map[key]
        new = new_map[key]

        old_description = set(old.description)
        new_description = set(new.description)

        details[key] = {
            "duration": {
                "old": old.duration,
                "new": new.duration,
                "changed": old.duration != new.duration
            },
            "description": {
                "new": new_description - old_description,
                "missing": old_description - new_description,
                "common": old_description & new_description
            }
        }

    return {
        "new": new_entries,
        "missing": missing_entries,
        "common": common_entries,
        "details": details
    }

def compare_extracurricular(existing_profile, new_profile):

    existing_activities = {
        activity.title
        for activity in existing_profile.extracurricular_activities
    }

    new_activities = {
        activity.title
        for activity in new_profile.extracurricular_activities
    }

    new_entries = new_activities - existing_activities
    missing_entries = existing_activities - new_activities
    common_entries = existing_activities & new_activities

    existing_map = {
        activity.title: activity
        for activity in existing_profile.extracurricular_activities
    }

    new_map = {
        activity.title: activity
        for activity in new_profile.extracurricular_activities
    }

    details = {}

    for title in common_entries:

        old = existing_map[title]
        new = new_map[title]

        old_description = set(old.description)
        new_description = set(new.description)

        details[title] = {
            "organisation": {
                "old": old.organisation,
                "new": new.organisation,
                "changed": old.organisation != new.organisation
            },
            "duration": {
                "old": old.duration,
                "new": new.duration,
                "changed": old.duration != new.duration
            },
            "description": {
                "new": new_description - old_description,
                "missing": old_description - new_description,
                "common": old_description & new_description
            }
        }

    return {
        "new": new_entries,
        "missing": missing_entries,
        "common": common_entries,
        "details": details
    }

def compare_online_profiles(existing_profile, new_profile):

    existing_profiles = {
        profile.platform: profile.url
        for profile in existing_profile.online_profiles.profiles
    }

    new_profiles = {
        profile.platform: profile.url
        for profile in new_profile.online_profiles.profiles
    }

    existing_platforms = set(existing_profiles)
    new_platforms = set(new_profiles)

    new_entries = new_platforms - existing_platforms
    missing_entries = existing_platforms - new_platforms
    common_entries = existing_platforms & new_platforms

    details = {}

    for platform in common_entries:

        old_url = existing_profiles[platform]
        new_url = new_profiles[platform]

        details[platform] = {
            "old": old_url,
            "new": new_url,
            "changed": old_url != new_url
        }

    return {
        "new": new_entries,
        "missing": missing_entries,
        "common": common_entries,
        "details": details
    }

def compare_coursework(existing_profile, new_profile):

    existing_coursework = set(existing_profile.coursework)
    new_coursework = set(new_profile.coursework)

    return {
        "new": new_coursework - existing_coursework,
        "missing": existing_coursework - new_coursework,
        "common": existing_coursework & new_coursework
    }

def compare_profiles(existing_profile, new_profile):

    personal_info_result = compare_personal_info(existing_profile, new_profile)

    summary_result = compare_summary(existing_profile, new_profile),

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