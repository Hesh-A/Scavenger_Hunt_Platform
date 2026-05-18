"""
Load challenges from challenge.yaml files under the challenges directory.

Usage:
    python -m scripts.load_challenges
"""

import sys
from pathlib import Path

import yaml
from sqlmodel import select

# Allow running from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import Challenge, CtfDB  

CHALLENGES_DIR = Path("challenges")

DIFFICULTY_ORDER = {
    "very easy": 0,
    "easy": 1,
    "medium": 2,
    "hard": 3,
    "very hard": 4,
}


def load_challenges(challenges_dir: Path = CHALLENGES_DIR) -> None:
    CtfDB.init()

    raw: list[dict] = []
    for yaml_file in challenges_dir.rglob("challenge.yaml"):
        if yaml_file.is_file():
            with open(yaml_file, encoding="utf-8") as f:
                data = yaml.safe_load(f)
                # Infer category from directory path
                parts = yaml_file.parts
                if "MurderMystery" in parts:
                    data["category"] = "murder_mystery"
                else:
                    data["category"] = None
                raw.append(data)

    raw.sort(key=lambda x: DIFFICULTY_ORDER.get(x.get("difficulty", "").lower(), 999))

    with CtfDB.session() as session:
        existing_challenges = {
            challenge.title.strip().lower(): challenge
            for challenge in session.exec(select(Challenge)).all()
        }

        created_count = 0
        updated_count = 0

        for data in raw:
            title_key = data["title"].strip().lower()
            if title_key in existing_challenges:
                challenge = existing_challenges[title_key]
                challenge.points = data["points"]
                challenge.difficulty = data["difficulty"]
                challenge.description = data["description"]
                challenge.category = data.get("category")
                updated_count += 1
                print(f"Updated challenge: {data['title']}")
            else:
                challenge = Challenge(
                    title=data["title"],
                    points=data["points"],
                    difficulty=data["difficulty"],
                    description=data["description"],
                    category=data.get("category"),
                )
                session.add(challenge)
                existing_challenges[title_key] = challenge
                created_count += 1
                print(f"Created challenge: {data['title']}")

        session.commit()
        print(
            f"Challenges synced. Created: {created_count}, Updated: {updated_count}, "
            f"Total: {len(existing_challenges)}"
        )

    # Second pass: set prerequisite_challenge_id from prerequisite_title fields
    prereq_pairs = [
        (data["title"].strip(), data["prerequisite_title"].strip())
        for data in raw
        if data.get("prerequisite_title")
    ]
    if prereq_pairs:
        with CtfDB.session() as session:
            all_challenges = {
                c.title.strip().lower(): c
                for c in session.exec(select(Challenge)).all()
            }
            for title, prereq_title in prereq_pairs:
                challenge = all_challenges.get(title.lower())
                prereq = all_challenges.get(prereq_title.lower())
                if challenge and prereq:
                    challenge.prerequisite_challenge_id = prereq.id
                    print(f"Linked prerequisite: '{title}' requires '{prereq_title}'")
                elif not prereq:
                    print(f"WARNING: prerequisite '{prereq_title}' not found for '{title}'")
            session.commit()


if __name__ == "__main__":
    load_challenges()
