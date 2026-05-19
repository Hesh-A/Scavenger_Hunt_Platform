#!/usr/bin/env python3
"""
Add question-based system to CTF challenges.

This script applies custom questions to challenges.

Usage:
    python scripts/add_questions_with_points.py
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from sqlmodel import select

from database import Challenge, CtfDB, Question

# add the question entries here .
CUSTOM_QUESTIONS_BY_CHALLENGE: dict[str, list[dict]] = {
    "Challenge 1": [
        {
            "text": "What visual clue in the image indicates that the country where it was taken is Australia?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "000",
            "answer_type": "partial",  # accepts partial matches, so "000" would be correct for "AUSTRALIA 000"
            "instructions": "Give a specific visual clue.",
        },
        {
            "text": "Using open-source techniques, where can this image be geographically placed?",
            "type": "text",
            "required": True,
            "points": 150,
            "expected_answer": "Kathleen McArthur",
            "answer_type": "partial",  # accepts partial matches, so "Kathleen McArthur" would be correct for "Kathleen McArthur Conservation Park"
            "instructions": "Give the specific name of the location.",
        },
        {
            "text": "The vegetation in the background can be used to support the suspected country or region. Identify the main plant type.",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "Paperbark",
            "answer_type": "partial",  # accepts partial matches, so "Paperbark" would be correct for "Paperbark Tree" or "long leaved Paperbark"
            "instructions": "Give the specific name of the plant. (No scientific names, just common names are fine.)",
        },
    ],
    "Challenge 2": [
        {
            "text": "What does the number plate in image two give away about the location where the photo was taken?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Istanbul",
            "answer_type": "partial",  # accepts partial matches, so "Istanbul" would be correct for "Istanbul T34"
            "instructions": "Give the specific name of the location.",
        },
        {
            "text": "Where does the metadata of image three point at ",
            "type": "coordinate_blocks",
            "required": True,
            "points": 100,
            "expected_answer": "40.94296389,27.31072500 ",
            "answer_type": "exact",
            "instructions": "Enter coordinates as latitude,longitude using decimal degrees upto 6 decimal points (for example: 9.486667,75.364258)",
        },
        {
            "text": "What word/s were cut out from the chair in image 1",
            "type": "text",
            "required": True,
            "points": 125,
            "expected_answer": "Istanbul Büyükşehir Belediyesi",
            "answer_type": "exact",
            "instructions": "Use the exact words of the text on the chair, including spaces, punctuation and any special characters. (For example: ü is a special character, so it should be included as is in the answer.)",
        },
    ],
    "Challenge 3": [
        {
            "text": 'Using the page for the Bachelor of IT <a href="https://www.griffith.edu.au/study/degrees/bachelor-of-information-technology-1538">link</a>, what is the difference in Fee per CP to study Bachelor of IT in 2021 vs. 2023?',
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "31",
            "answer_type": "partial",  # accepts partial matches, so "31" would be correct for "31 Fee per CP"
            "instructions": "Enter the amount of money",
        },
        {
            "text": "Using the same page for the Bachelor of IT as in Q1, what is the name of the major from the 2021 offering of Bachelor of IT that is no longer offered at Griffith (as of 2026)?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Information Systems",
            "answer_type": "partial",  # accepts partial matches, so "Information Systems" would be correct for "Information Systems Major"
            "instructions": "Enter the name of the major",
        },
        {
            "text": 'Using the page for the School of ICT <a href="https://www.griffith.edu.au/griffith-sciences/school-information-communication-technology">link</a>, What IT degree from 2021-2023 that is no longer offered at Griffith (as of 2024) and ',
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Intelligent Digital Technologies",
            "answer_type": "partial",  # accepts partial matches, so "Intelligent Digital Technologies" would be correct for "Intelligent Digital Technologies Degree"
            "instructions": "Enter the name of the degree",
        },
        {
            "text": "What is the intended start date of that course (not Postgraduate/Honours degree)",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "2021",
            "answer_type": "partial",  # accepts partial matches, so "2021" would be correct for "2021 Start Date"
            "instructions": "Enter the date as YYYY - MM",
        },
        {
            "text": "Using the same website, What is the new ICT degree that was added in 2024",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Cyber Security",
            "answer_type": "partial",  # accepts partial matches, so "Cyber Security" would be correct for "Cyber Security Degree"
            "instructions": "Enter the name of the degree",
        },
    ],
    "Challenge 4": [
        {
            "text": "In the social media account that contains a photo of a ferris wheel and city skyscrapers, list:<br>a)	Which country the photo was taken in",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Singapore",
            "answer_type": "exact",
            "instructions": "Enter the name of the country",
        },
        {
            "text": "Which landmark the photo was taken from",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Bay East",
            "answer_type": "partial",  # accepts partial matches, so "Bay East" would be correct for "Bay East Landmark"
            "instructions": "Enter the name of the landmark",
        },
        {
            "text": "What is the full name of the email address' owner?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Mark Dunman",
            "answer_type": "partial",  # accepts partial matches, so "Mark Dunman" would be correct for "Mark Dunman for Mark Dunman Email"
            "instructions": "Enter the fullname as: Firstname Lastname",
        },
        {
            "text": "What city is the owner originally from?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Sydney",
            "answer_type": "exact",
            "instructions": "Enter the city",
        },
        {
            "text": "In the post that contains a photo of a Jollibee sign, what is the road that this Jollibee is located on (including the street number)?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "304 Orchard",
            "answer_type": "partial",  # accepts partial matches, so "304 Orchard" would be correct for "304 Orchard Street"
            "instructions": "Enter the street name",
        },
        {
            "text": "What is the username of the correct social media account?<br>Hint: you may want to check the hashtags and the content themselves for clues.",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "marktheman2026",
            "answer_type": "exact",
            "instructions": "Enter the exact username",
        },
        {
            "text": "Which platform is the correct social media account on?<br>Hint: you may want to check the hashtags and the content themselves for clues.",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Insta",
            "answer_type": "partial",  # accepts partial matches, so "Insta" would be correct for "Instagram"
            "instructions": "Enter the name of the platform",
        },
        {
            "text": "Which social media platform in this challenge did NOT contain use of generative AI designed to mislead you?",
            "type": "single_select",
            "required": True,
            "points": 50,
            "expected_answer": "Instagram",
            "answer_type": "multiple_choice",
            "options": ["X/Twitter", "TikTok", "Instagram"],
            "instructions": "Select the platform that didn't contain deceptive generative AI",
        },
    ],
    "Challenge 5": [
        {
            "text": "Identify the exact date the photo was taken.",
            "type": "date_blocks",
            "required": True,
            "points": 25,
            "expected_answer": "2020 - 10 - 12",
            "answer_type": "exact",
            "instructions": "Enter the date as YYYY - MM - DD using the blocks above",
        },
        {
            "text": "Identify the time the photo was taken.",
            "type": "time_blocks",
            "required": True,
            "points": 25,
            "expected_answer": "13:54:00",
            "answer_type": "exact",
            "instructions": "Enter the time as HH:MM:SS using 24-hour format",
        },
        {
            "text": "Identify the device used to take the photo.",
            "type": "text",
            "required": True,
            "points": 25,
            "expected_answer": "OPPOA5",
            "answer_type": "partial",  # accepts partial matches, so "OPPOA5" would be correct for "OPPOA5s"
            "instructions": "Enter the full device model name",
        },
        {
            "text": " Does the elevated surface where the photo has been taken appear to be man-made or a natural structure?",
            "type": "single_select",
            "required": True,
            "points": 50,
            "expected_answer": "Man-made",
            "answer_type": "exact",
            "instructions": "Select whether the elevated surface appears to be man-made or a natural structure.",
            "options": ["Man-made", "Natural"],
        },
        {
            "text": "Find the exact coordinates of the place where the photo was taken?",
            "type": "coordinate_blocks",
            "required": True,
            "points": 175,
            "expected_answer": "7.488667,80.366558",  # will change later to match the actual EXIF data of the photo
            "answer_type": "exact",
            "instructions": "Enter coordinates as latitude,longitude using decimal degrees upto 6 decimal points (for example: 9.486667,75.364258)",
        },
    ],
    "Challenge 6": [
        {
            "text": "Identify the software used to create the PDF.",
            "type": "text",
            "required": True,
            "points": 25,
            "expected_answer": "Microsoft Word",
            "answer_type": "partial",  # accepts partial matches, so "Microsoft Word" would be correct for "Microsoft Word for Microsoft 365"
            "instructions": "Enter the full software name",
        },
        {
            "text": "Identify the exact creation date of the PDF.",
            "type": "date_blocks",
            "required": True,
            "points": 25,
            "expected_answer": "2026 - 04 - 21",
            "answer_type": "exact",
            "instructions": "Enter the date as YYYY - MM - DD using the blocks above",
        },
        {
            "text": "Identify the exact creation time of the PDF.",
            "type": "time_blocks",
            "required": True,
            "points": 25,
            "expected_answer": "14:00:00",
            "answer_type": "exact",
            "instructions": "Enter the time as HH:MM:SS using 24-hour format",
        },
        {
            "text": "Using the business details found in the pdf: Does the NGO appear to be real?(Yes/No) ",
            "type": "single_select",
            "required": True,
            "points": 50,
            "expected_answer": "Yes",
            "answer_type": "multiple_choice",
            "options": ["Yes", "No"],
            "instructions": "Select whether the NGO appears genuine based on your findings.",
        },
        {
            "text": "Which of the following statements support the above conclusion?",
            "type": "multi_select",
            "required": True,
            "points": 50,
            "expected_answer": "The registration number 197200983X cannot be found in open-source registries such as ACRA, suggesting it is invalid or fabricated.|The address 21 North Bridge Road, 07-412 does not correspond to any valid or matching business address on record|A reverse image search of the RCAF logo returns results linking it to stock image websites, indicating it is not an original logo.|The contact phone number provided contains more digits than the standard Singapore format allows, raising authenticity concerns|The .sg.org email domain combination is unconventional and not consistent with legitimate Singaporean organisations",
            "answer_type": "multiple_select",
            "options": [
                "The registration number 197200983X cannot be found in open-source registries such as ACRA, suggesting it is invalid or fabricated.",
                "The registration number is verified and listed on the Charity Portal Singapore under active NGOs",
                "The address 21 North Bridge Road, 07-412 does not correspond to any valid or matching business address on record",
                "A reverse image search of the RCAF logo returns results linking it to stock image websites, indicating it is not an original logo.",
                "The contact phone number provided contains more digits than the standard Singapore format allows, raising authenticity concerns",
                "The organization is listed as an approved Institution of a Public Character (IPC) by the Commissioner of Charities",
                "The .sg.org email domain combination is unconventional and not consistent with legitimate Singaporean organisations",
            ],
            "instructions": "Select all statements that support the above conclusion.",
        },
    ],
    "Challenge 7": [
        {
            "text": "A suspect was reported to have boarded a train at Fortitude Valley station in Brisbane, Australia, at 4:54 am on the 12th of May 2026. If the train they boarded was going South on the Caboolture line, what is the furthest station they could have got to on this one train trip?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Rosewood",
            "answer_type": "partial",  # accepts partial matches, so "Rosewood" would be correct for "Rosewood Station"
            "instructions": "Enter just the name of the train station",
        },
        {
            "text": "A suspect was reported to have boarded a train at Petrie Station in Moreton Bay, Australia, at around 7:10am on the 13th of April 2026. What is the furthest station South they could have got to in just over an hour using only their go-card?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Roma",
            "answer_type": "partial",  # accepts partial matches, so "Microsoft Word" would be correct for "Microsoft Word for Microsoft 365"
            "instructions": "Enter just the name of the train station",
        },
    ],
    "Challenge 8": [
        {
            "text": "What is the name of the station that broadcasts Sample 1?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Yes",
            "answer_type": "partial",  # accepts partial matches, so "Yes" would be correct for "Yes FM Radio Station"
            "instructions": "Enter the full name of the radio station (not just the frequency)",
        },
        {
            "text": "What is the name of the station that broadcasts Sample 2?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Kalaallit Nunaata Radioa",
            "answer_type": "partial",  # accepts partial matches, so "Kalaallit Nunaata Radioa" would be correct for "Kalaallit Nunaata Radioa FM Radio Station"
            "instructions": "Enter the full name of the radio station (not just the frequency)",
        },
        {
            "text": "If FM samples 3-6 were recorded from a country's capital city, what country would this be?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Belgium",
            "answer_type": "partial",  # accepts partial matches, so "Belgium" would be correct for "Belgium FM Radio Station"
            "instructions": "Enter the name of the country",
        },
    ],
    "Challenge 9": [
        {
            "text": "What nickname does this article claim Anthony Albanese is being labelled as?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Airbus Albo",
            "answer_type": "exact",  # accepts exact matches only
            "instructions": "Enter the exact nickname mentioned in the article.",
        },
        {
            "text": "According to the article from Q1, had Albanese travelled on more ministerial trips than Scott Morrison at the same point in his political career?",
            "type": "single_select",
            "required": True,
            "points": 50,
            "expected_answer": "Yes",
            "answer_type": "multiple_choice",
            "options": ["Yes", "No"],
            "instructions": "Select the correct answer.",
        },
        {
            "text": "Which city outside of Australia does the article from Q1 say that Albanese will be travelling to on his latest ministerial trip?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "San Francisco",
            "answer_type": "partial",  # accepts partial matches, so "San Francisco" would be correct for "San Francisco City"
            "instructions": "Enter the name of the city.",
        },
        {
            "text": "Do a quick Google search about the nickname you found from Q1. Which world leader keeps being framed in multiple news articles for posting a fake tweet in early 2026 calling the Prime Minister this nickname?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Donald Trump",
            "answer_type": "partial",  # accepts partial matches, so "Donald Trump" would be correct for "Donald J. Trump"
            "instructions": "Enter the full name of the world leader.",
        },
        {
            "text": "What is the one visual aspect of the fake tweet that easily discerns this to a real tweet made on X? (Hint: it is a visual aspect that is used commonly in CSS styling)",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Font",
            "answer_type": "partial",  # accepts partial matches, so "Font" would be correct for "Font Style" or "Font Family"
            "instructions": "Enter the visual aspect of the fake tweet that discerns it from a real tweet.",
        },
    ],
    "Challenge 10": [
        {
            "text": "What is the name of the road the photographer is standing on?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Logan",
            "answer_type": "partial",  # accepts partial matches, so "Logan" would be correct for "Logan Road" or "Logan Rd"
            "instructions": "Enter the full road name",
        },
        {
            "text": "What time was this image taken ?",
            "type": "single_select",
            "required": True,
            "points": 75,
            "expected_answer": "Morning",
            "answer_type": "multiple_choice",
            "options": ["Morning", "Afternoon", "Evening"],
            "instructions": "Select the time of day the image was taken.",
        },
        {
            "text": "What type of cuisine does the restaurant in the image primarily offer?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Burger",
            "answer_type": "partial",  # accepts partial matches, so "Burger" would be correct for "Burger Joint" or "Burgers"
            "instructions": "Enter the type of cuisine (food) the restaurant primarily offers.",
        },
        {
            "text": "What is the name of the shopping complex that houses the restaurant?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Village Upper Mount Gravatt",
            "answer_type": "partial",  # accepts partial matches, so "Village Upper Mount Gravatt" would be correct for "The Village Upper Mount Gravatt Shopping Centre"
            "instructions": "Enter the full name of the shopping complex that houses the restaurant.",
        },
    ],
    "Challenge 11": [
        {
            "text": "What is the full domain of the email server it was sent from?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "mail.primeshift-agency.net",
            "answer_type": "exact",
            "instructions": "Enter the full domain name",
        },
        {
            "text": "What is the city and country the email was sent from?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Moscow Russia",
            "answer_type": "exact",
            "instructions": "Answer should be in form, City Country",
        },
        {
            "text": "What mail client was used to send the email?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "The Bat! 10.5 (64-bit)",
            "answer_type": "exact",
            "instructions": "Enter the full string that represents the email client",
        },
        {
            "text": "What is the subject line of the email?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "[URGENT] Falsified trial data - Nexagen Pharmaceuticals",
            "answer_type": "exact",
            "instructions": "Enter the decoded string of the subject line",
        },
    ],
}


# validate the question data before adding to the database, ensures required fields are present and correctly formatted
def build_question(
    *,
    challenge_id: int,
    question_text: str,
    question_type: str,
    required: bool,
    points: int,
    order: int,
    expected_answer: str,
    answer_type: str,
    options: list[str] | None = None,
    case_sensitive: bool = False,
    tolerance: float | None = None,
    instructions: str | None = None,
    hint: str | None = None,
    hint_unlock_attempts: int = 3,
) -> Question:
    return Question(
        challenge_id=challenge_id,
        question_text=question_text,
        question_type=question_type,
        required=required,
        points=points,
        order=order,
        expected_answer=expected_answer,
        answer_type=answer_type,
        options=options,
        case_sensitive=case_sensitive,
        tolerance=tolerance,
        instructions=instructions,
        hint=hint,
        hint_unlock_attempts=hint_unlock_attempts,
    )


def add_questions():
    """Apply only team-defined custom questions (default questions are disabled)."""

    print("Default questions are disabled.")
    print("Only CUSTOM_QUESTIONS_BY_CHALLENGE entries will be applied.")
    apply_custom_question_overrides(replace_existing=True)


def add_custom_questions(
    challenge_title: str, questions_data: list, *, replace_existing: bool = False
):
    """
    Add custom questions for a specific challenge.

    Args:
        challenge_title: Name of the challenge
                questions_data: List of dicts with question info
                                             [{"text": "Question?", "type": "text", "required": True, "points": 100,
                                                 "expected_answer": "8080", "answer_type": "exact"}, ...]
    """
    CtfDB.init()

    with CtfDB.session() as session:
        challenge = session.exec(
            select(Challenge).where(Challenge.title == challenge_title)
        ).first()

        if not challenge:
            print(f" Challenge '{challenge_title}' not found!")
            return

        print(f"Adding custom questions to: {challenge_title}")

        if replace_existing:
            existing_questions = session.exec(
                select(Question).where(Question.challenge_id == challenge.id)
            ).all()
            for question in existing_questions:
                session.delete(question)
            session.commit()
            print(f"  Removed {len(existing_questions)} existing question(s)")

        for i, q_data in enumerate(questions_data, 1):
            missing_keys = [
                key
                for key in ("text", "expected_answer", "answer_type")
                if key not in q_data
            ]
            if missing_keys:
                raise ValueError(
                    f"Question {i} for '{challenge_title}' is missing required field(s): {', '.join(missing_keys)}"
                )

            question = build_question(
                challenge_id=challenge.id,
                question_text=q_data["text"],
                question_type=q_data.get("type", "text"),
                required=q_data.get("required", True),
                points=q_data.get("points", 10),
                order=i,
                expected_answer=q_data["expected_answer"],
                answer_type=q_data["answer_type"],
                options=q_data.get("options"),
                case_sensitive=q_data.get("case_sensitive", False),
                tolerance=q_data.get("tolerance"),
                instructions=q_data.get("instructions"),
                hint=q_data.get("hint"),
                hint_unlock_attempts=q_data.get("hint_unlock_attempts", 3),
            )
            session.add(question)

        session.commit()
        total_points = sum(q.get("points", 10) for q in questions_data)
        print(f" Added {len(questions_data)} questions (Total: {total_points} points)")


def apply_custom_question_overrides(*, replace_existing: bool = True):
    """Apply configured custom question sets for specific challenges."""
    if not CUSTOM_QUESTIONS_BY_CHALLENGE:
        print("No custom question overrides configured.")
        return

    print("\nApplying custom question overrides...")
    for challenge_title, questions_data in CUSTOM_QUESTIONS_BY_CHALLENGE.items():
        add_custom_questions(
            challenge_title,
            questions_data,
            replace_existing=replace_existing,
        )


if __name__ == "__main__":
    add_questions()
