import json
from pathlib import Path

from app.parser import extract_text, extract_links
from app.gemini_client import extract_profile
from app.profile_store import load_profile, save_profile
from app.compare import compare_profiles
from app.review import generate_review, set_change_decision
from app.profile_updater import apply_approved_changes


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

    save_profile(updated_profile, str(master_path))

    updated_profile = apply_approved_changes(
        old_profile,
        review
    )

    save_profile(updated_profile, str(master_path))

    print("\n" + "=" * 55)
    print("PROFILE UPDATE COMPLETE")
    print(f"Approved changes: {approved}")
    print(f"Rejected changes: {rejected}")
    print(f"Review saved at: {review_path}")
    print(f"Master profile: {master_path}")


def main():

    master_path = Path("data/master_profile.json")

    # First run: file does not exist or is empty.
    if not master_path.exists() or master_path.stat().st_size == 0:
        create_profile()

    # Subsequent runs: load and update existing profile.
    else:
        update_profile()


if __name__ == "__main__":
    main()
