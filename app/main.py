import json
from pathlib import Path

from app.parser import extract_text, extract_links
from app.gemini_client import extract_profile
from app.profile_store import load_profile, save_profile
from app.compare import compare_profiles
from app.review import generate_review, set_change_decision
from app.profile_updater import apply_approved_changes
from app.profile_manager import (
    delete_profile_entry,
    delete_profile_detail,
    save_profile_with_backup,
    list_profile_backups,
    restore_profile_backup
)

def create_profile():

    resume_path = Path("data/my_resume.pdf")
    master_path = Path("data/master_profile.json")

    if not resume_path.exists():
        raise FileNotFoundError(
            f"Resume not found: {resume_path}"
        )

    print("\nNo existing master profile found.")
    print("Starting first-time profile creation...\n")

    print("Extracting resume text...")
    resume_text = extract_text(str(resume_path))

    print("Extracting hyperlinks...")
    resume_links = extract_links(str(resume_path))

    print(f"Extracted {len(resume_text)} characters.")
    print(f"Found {len(resume_links)} hyperlinks.")

    print("\nSending resume to Gemini...")
    new_profile = extract_profile(resume_text, resume_links)

    print("\nProfile extracted successfully.")

    print("\nReview the extracted profile before saving:")
    print(
        json.dumps(
            new_profile.model_dump(mode="json"),
            indent=4,
            ensure_ascii=False
        )
    )

    confirmation = input(
        "\nSave this as your master profile? [Y/N]: "
    ).strip().lower()

    if confirmation not in ["y", "yes"]:
        print("Profile creation cancelled.")
        return

    save_profile(new_profile, str(master_path))

    print("\nMASTER PROFILE CREATED SUCCESSFULLY")


def update_profile():

    resume_path = Path("data/updated_resume.pdf")
    master_path = Path("data/master_profile.json")
    review_path = Path("data/profile_review.json")

    if not resume_path.exists():
        raise FileNotFoundError(
            f"Updated resume not found: {resume_path}"
        )

    print("Loading existing master profile...")
    old_profile = load_profile(str(master_path))

    print("\nExtracting resume text...")
    resume_text = extract_text(str(resume_path))

    print("Extracting hyperlinks...")
    resume_links = extract_links(str(resume_path))

    print(f"Extracted {len(resume_text)} characters.")
    print(f"Found {len(resume_links)} hyperlinks.")

    print("\nSending updated resume to Gemini...")
    new_profile = extract_profile(resume_text, resume_links)

    print("\nComparing profiles...")

    comparison = compare_profiles(old_profile, new_profile)
    review = generate_review(comparison)

    if not review.changes:
        print("\nNo changes detected.")
        return

    print(f"\nFound {len(review.changes)} proposed changes.")

    for index, change in enumerate(review.changes):

        print("\n" + "=" * 55)
        print(f"CHANGE {index + 1}/{len(review.changes)}")
        print(f"Section: {change.section}")
        print(f"Type: {change.change_type}")

        if change.change_type == "new":
            print("\nNew value:")
            print(
                json.dumps(
                    change.new_value,
                    indent=4,
                    ensure_ascii=False
                )
            )

        elif change.change_type == "modified":
            print("\nOld value:")
            print(
                json.dumps(
                    change.old_value,
                    indent=4,
                    ensure_ascii=False
                )
            )

            print("\nNew value:")
            print(
                json.dumps(
                    change.new_value,
                    indent=4,
                    ensure_ascii=False
                )
            )

        decision = input(
            "\nApprove or Reject? [A/R]: "
        ).strip().lower()

        while decision not in ["a", "r"]:
            decision = input(
                "Please enter A or R: "
            ).strip().lower()

        set_change_decision(
            review,
            index,
            "approved" if decision == "a" else "rejected"
        )

        print(
            "Approved."
            if decision == "a"
            else "Rejected."
        )

    # Save review separately
    review_data = review.model_dump(mode="json")

    with open(review_path, "w", encoding="utf-8") as file:
        json.dump(
            review_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    approved = sum(
        change.decision == "approved"
        for change in review.changes
    )

    rejected = sum(
        change.decision == "rejected"
        for change in review.changes
    )

    print("\n" + "=" * 55)
    print("FINAL REVIEW SUMMARY")
    print(f"Approved changes: {approved}")
    print(f"Rejected changes: {rejected}")

    if approved == 0:
        print("\nNo approved changes. Master profile remains unchanged.")
        return

    while True:
        confirmation = input(
            "\nApply approved changes to master profile? [A/R]: "
        ).strip().lower()

        if confirmation in ["a", "y", "yes"]:
            break

        elif confirmation in ["r", "n", "no"]:
            print("Update cancelled. Master profile remains unchanged.")
            return

        else:
            print("Invalid input. Please type only A/Y to apply or R/N to cancel.")

    updated_profile = apply_approved_changes(
        old_profile,
        review
)

    backup = save_profile_with_backup(
        updated_profile,
        str(master_path)
    )
    print("\n" + "=" * 55)
    print("PROFILE UPDATE COMPLETE")
    print(f"Approved changes: {approved}")
    print(f"Rejected changes: {rejected}")
    print(f"Review saved at: {review_path}")
    print(f"Master profile: {master_path}")
    print(f"Previous profile backed up at: {backup}")


def run_profile_workflow():
    master_path = Path("data/master_profile.json")

    if not master_path.exists() or master_path.stat().st_size == 0:
        create_profile()
    else:
        update_profile()


def get_profile_sections(profile):

    return {
        "1": ("Education", profile.education),
        "2": ("Projects", profile.projects),
        "3": ("Experience", profile.experience),
        "4": ("Achievements", profile.achievements),
        "5": (
            "Positions of Responsibility",
            profile.positions_of_responsibility
        ),
        "6": (
            "Extracurricular Activities",
            profile.extracurricular_activities
        ),
        "7": ("Coursework", profile.coursework),
        "8": (
            "Online Profiles",
            profile.online_profiles.profiles
        ),
        "9": ("Skill Categories", profile.skills.categories),
        "10": ("Personal Information", [profile.personal_info]),
        "11": ("Profile Summary",[profile.summary] if profile.summary is not None else [])
    }


def select_profile_section(profile):

    sections = get_profile_sections(profile)

    print("\nSelect a section:\n")

    for key, (name, entries) in sections.items():
        print(f"{key}. {name} ({len(entries)} entries)")

    print("0. Back")

    choice = input("\nEnter your choice: ").strip()

    if choice == "0":
        return None

    if choice not in sections:
        print("Invalid choice.")
        return None

    return choice, sections[choice]


def delete_entry_menu():

    master_path = Path("data/master_profile.json")

    if not master_path.exists():
        print("No master profile found.")
        return

    profile = load_profile(str(master_path))

    selection = select_profile_section(profile)

    if selection is None:
        return

    choice, (section_name, entries) = selection

    if choice in ("10", "11"):
        print(
            "\nUse 'Delete Individual Detail' "
            "to remove personal information or summary."
        )
        return

    if not entries:
        print(f"\nNo entries found in {section_name}.")
        return

    print(f"\n====== {section_name} ======")

    for index, entry in enumerate(entries):
        if hasattr(entry, "model_dump"):
            details = entry.model_dump(mode="json")
            print(f"\n{index + 1}.")
            print(json.dumps(details, indent=4, ensure_ascii=False))
        else:
            print(f"{index + 1}. {entry}")

    try:
        index = int(input("\nSelect entry to delete (0 to cancel): "))

        if index == 0:
            return

        if index < 1 or index > len(entries):
            print("Invalid entry number.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    selected_entry = entries[index - 1]

    print("\nYou selected:")
    print(selected_entry)

    confirmation = input(
        "\nAre you sure you want to delete this entry? [Y/N]: "
    ).strip().lower()

    if confirmation not in ["y", "yes"]:
        print("Deletion cancelled.")
        return

    section_keys = {
        "1": "education",
        "2": "projects",
        "3": "experience",
        "4": "achievements",
        "5": "positions_of_responsibility",
        "6": "extracurricular_activities",
        "7": "coursework",
        "8": "online_profiles",
        "9": "skill_categories"
    }

    delete_profile_entry(
        profile,
        section_keys[choice],
        index - 1
    )

    backup = save_profile_with_backup(
        profile,
        str(master_path)
    )

    print("\nEntry deleted successfully.")
    print(f"Backup created at: {backup}")


def delete_detail_menu():

    master_path = Path("data/master_profile.json")

    if not master_path.exists():
        print("No master profile found.")
        return

    profile = load_profile(str(master_path))

    selection = select_profile_section(profile)

    if selection is None:
        return

    choice, (section_name, entries) = selection

    if not entries:
        print(f"\nNo entries found in {section_name}.")
        return

    section_keys = {
        "1": "education",
        "2": "projects",
        "3": "experience",
        "4": "achievements",
        "5": "positions_of_responsibility",
        "6": "extracurricular_activities",
        "9": "skills",
        "10": "personal_info",
        "11": "summary"
    }

    section = section_keys.get(choice)

    if section is None:
        print("Individual detail deletion is not supported for this section yet.")
        return

    print(f"\n====== {section_name} ======")

    for index, entry in enumerate(entries):
        print(f"\n{index + 1}. {entry}")

    try:
        index = int(input("\nSelect entry (0 to cancel): "))

        if index == 0:
            return

        if index < 1 or index > len(entries):
            print("Invalid entry number.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    if section == "summary":
        target = profile
    else:
        target = entries[index - 1]

    if section == "skills":
        fields = ["skills"]

    else:
        fields = {
            "personal_info": ["email", "phone"],
            "summary": ["summary"],
            "education": [
                "field_of_study", "graduation_year", "grade"
            ],
            "projects": [
                "technologies", "description", "github", "live"
            ],
            "experience": ["description", "duration"],
            "achievements": ["description", "date"],
            "positions_of_responsibility": [
                "description", "duration"
            ],
            "extracurricular_activities": [
                "description", "organisation", "duration"
            ]
        }[section]

    print("\nAvailable details:")

    available_fields = []

    for field in fields:
        value = getattr(target, field)

        if value is None or value == []:
            continue

        available_fields.append(field)
        print(f"{len(available_fields)}. {field}: {value}")

    if not available_fields:
        print("No deletable details found.")
        return

    try:
        field_choice = int(
            input("\nSelect detail to delete (0 to cancel): ")
        )

        if field_choice == 0:
            return

        if field_choice < 1 or field_choice > len(available_fields):
            print("Invalid detail selection.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    field = available_fields[field_choice - 1]
    value = getattr(target, field)

    detail_index = None

    if isinstance(value, list):

        print("\nSelect item to delete:")

        for i, item in enumerate(value):
            print(f"{i + 1}. {item}")

        try:
            detail_index = int(
                input("\nEnter item number (0 to cancel): ")
            )

            if detail_index == 0:
                return

            if detail_index < 1 or detail_index > len(value):
                print("Invalid item number.")
                return

        except ValueError:
            print("Please enter a valid number.")
            return

        detail_index -= 1

    print("\nYou are about to delete:")

    if detail_index is not None:
        print(value[detail_index])
    else:
        print(f"{field}: {value}")

    confirmation = input(
        "\nConfirm deletion? [Y/N]: "
    ).strip().lower()

    if confirmation not in ["y", "yes"]:
        print("Deletion cancelled.")
        return

    delete_profile_detail(
        profile,
        section,
        index - 1,
        field,
        detail_index
    )

    backup = save_profile_with_backup(
        profile,
        str(master_path)
    )

    print("\nDetail deleted successfully.")
    print(f"Backup created at: {backup}")


def view_backup_menu():

    master_path = Path("data/master_profile.json")

    backups = list_profile_backups(str(master_path))

    if not backups:
        print("\nNo backups available.")
        return

    print("\n========== BACKUP HISTORY ==========")

    for index, backup in enumerate(backups):
        print(f"{index + 1}. {backup.name}")

    print("\nShowing newest backups first.")


def restore_backup_menu():

    master_path = Path("data/master_profile.json")

    if not master_path.exists():
        print("\nNo master profile found to restore.")
        return

    backups = list_profile_backups(str(master_path))

    if not backups:
        print("\nNo backups available.")
        return

    print("\n========== RESTORE BACKUP ==========")

    for index, backup in enumerate(backups):
        print(f"{index + 1}. {backup.name}")

    try:
        choice = int(
            input("\nSelect backup to restore (0 to cancel): ")
        )

        if choice == 0:
            return

        if choice < 1 or choice > len(backups):
            print("Invalid selection.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    selected_backup = backups[choice - 1]

    print(f"\nSelected backup: {selected_backup.name}")

    confirmation = input(
        "\nRestore this version? Your current profile will be backed up first. [Y/N]: "
    ).strip().lower()

    if confirmation not in ["y", "yes"]:
        print("Restoration cancelled.")
        return

    backup_path = restore_profile_backup(
        str(selected_backup),
        str(master_path)
    )

    print("\nProfile restored successfully.")
    print(f"Previous master profile backed up at: {backup_path}")


def manage_profile_menu():

    while True:
        print("\n" + "=" * 40)
        print("       PROFILE MANAGEMENT")
        print("=" * 40)
        print("1. Delete a complete entry")
        print("2. Delete an individual detail")
        print("3. View backup history")
        print("4. Restore a previous backup")
        print("0. Back")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            delete_entry_menu()

        elif choice == "2":
            delete_detail_menu()

        elif choice == "3":
            view_backup_menu()

        elif choice == "4":
            restore_backup_menu()

        elif choice == "0":
            break

        else:
            print("Invalid choice. Please try again.")


def main():

    while True:
        print("\n" + "=" * 40)
        print("             AVSAR")
        print("=" * 40)
        print("1. Create / Update Profile")
        print("2. Manage Master Profile")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            run_profile_workflow()

        elif choice == "2":
            manage_profile_menu()

        elif choice == "0":
            print("Exiting Avsar. Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()