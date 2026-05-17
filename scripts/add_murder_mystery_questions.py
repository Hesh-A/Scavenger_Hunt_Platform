#!/usr/bin/env python3
"""
Load all OSINT Murder Mystery questions into the database.

Each challenge section corresponds to one suspect's investigation, ending with
the Final Accusation section. Run this AFTER load_challenges.py so the murder
mystery challenge records already exist in the database.

Usage:
    python -m scripts.add_murder_mystery_questions
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from database import CtfDB, Question, Challenge
from sqlmodel import select


MURDER_MYSTERY_QUESTIONS: dict[str, list[dict]] = {

    # ─────────────────────────────────────────────────────────────────────────
    # Section 1 — Green: The Victim
    # ─────────────────────────────────────────────────────────────────────────
    "Green : The Victim": [
        {
            "text": "G-01: Using the first photo in Green's camera roll, identify the suburb or named area where he began his day.",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Albion",
            "answer_type": "partial",
            "instructions": "Enter the suburb or named area (e.g. 'Suburb Name' or 'Suburb Name Train Station').",
            "hint": "Try using the metadata from the first photo (reverse geocoding might help).",
        },
        {
            "text": "G-02a: Locate Green's Instagram post from the day of the murder. In decimal degrees latitude,longitude — where was that photo taken?",
            "type": "coordinate_blocks",
            "required": True,
            "points": 75,
            "expected_answer": "-27.481150,153.024186",
            "answer_type": "exact",
            "instructions": "Enter coordinates as latitude,longitude using decimal degrees up to 6 decimal places (e.g. -27.481150,153.024186).",
            "hint": "Find Green's Instagram by locating Mustard's username from screenshots in Green's camera roll. Green's post shows a statue — find the same image in Green's camera roll (Green_011.jpeg) which has metadata intact.",
        },
        {
            "text": "G-02b: When was Green's Instagram photo taken? (time only)",
            "type": "time_blocks",
            "required": True,
            "points": 50,
            "expected_answer": "11:58:00",
            "answer_type": "exact",
            "instructions": "Enter the time as HH:MM:SS using 24-hour format.",
            "hint": "Instagram strips metadata from posts — look at the same image in Green's camera roll (Green_011.jpeg) which retains the original EXIF timestamp.",
        },
        {
            "text": "G-03a: Green received a threatening DM before his final photos. Identify the platform it was sent on.",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Insta",
            "answer_type": "partial",
            "instructions": "Enter the name of the social media platform.",
            "hint": "Look through Green's camera roll for screenshots of messages. The app's interface should identify the platform.",
        },
        {
            "text": "G-03b: What format was the location used in the threatening DM?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "what3words",
            "answer_type": "partial",
            "instructions": "Enter the name of the location format (e.g. the service or system used to encode the location).",
            "hint": "The URL in the threatening message starts with 'w3w.co'. Search for this domain to identify which location format it belongs to.",
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    # Section 2 : White : Suspect 1
    # ─────────────────────────────────────────────────────────────────────────
    "White : Suspect 1": [
        {
            "text": "W-01a: White's earliest photo places him away from South Bank. Identify the suburb where the photo was taken.",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "Gravatt",
            "answer_type": "partial",
            "instructions": "Enter the suburb name.",
            "hint": "Extract GPS from the photo and reverse geocode on Google Maps. Look for a major shopping centre in the area.",
        },
        {
            "text": "W-01b: Calculate the travel time by public transport from White's earliest photo location to Griffith South Bank. How many minutes does the fastest route take?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "18",
            "answer_type": "numeric",
            "tolerance": 1.0,
            "instructions": "Enter the travel time in digits (minutes).",
            "hint": "Set Google Maps departure time to 10:31 am on Sunday 10 May 2026 and find the fastest public transport route to Griffith University South Bank campus.",
        },
        {
            "text": "W-02: Using White's last GPS location, calculate the walking time (in minutes) to the Gardens Point ferry wharf.",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "1",
            "answer_type": "numeric",
            "instructions": "Enter the walking time in digits (minutes). Enter 1 if less than 1 minute.",
            "hint": "Extract GPS from White's final photo and use Google Maps walking directions to the Gardens Point ferry wharf.",
        },
    
    ],

    # ─────────────────────────────────────────────────────────────────────────
    # Section 3 — Peacock : Suspect 2
    # ─────────────────────────────────────────────────────────────────────────
    "Peacock : Suspect 2": [
        {
            "text": "PC-01a: Using Peacock's 12:03 pm to 12:11 pm photos, plot his route on Google Maps. Name the bridge he crosses.",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Goodwill",
            "answer_type": "partial",
            "instructions": "Enter the name of the bridge.",
            "hint": "Extract GPS coordinates from Peacock's photos between 12:03 pm and 12:11 pm, plot them in sequence on Google Maps, and follow the route visually.",
        },
        {
            "text": "PC-01b: What street does Peacock's route end on (from the same 12:03 pm to 12:11 pm photos)?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Albert",
            "answer_type": "partial",
            "instructions": "Enter the street name.",
            "hint": "Continue following Peacock's plotted route to its last GPS point and identify the street name using Google Maps Street View.",
        },
        {
            "text": "PC-02: Check all photos on Peacock's device. How many did NOT contain location-based metadata?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "4",
            "answer_type": "partial",
            "instructions": "Enter the number of photos missing location metadata.",
            "hint": "Open each photo in Peacock's roll with ExifTool or check file properties. Count those where GPS/location fields are absent.",
        },
        {
            "text": "PC-03: Search Peacock's Instagram for posts or stories from 10 May 2026. Using his and other suspects' social media activity, what time was Peacock at Moo Moo?",
            "type": "time_blocks",
            "required": True,
            "points": 75,
            "expected_answer": "12:23:00",
            "answer_type": "partial",
            "instructions": "Enter the time as HH:MM:SS using 24-hour format.",
            "hint": "Find Peacock's Instagram via his connection to other suspects. Check his story highlights from 10 May 2026, then cross-reference Plum's social media for a timestamp at Moo Moo.",
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    # Section 4 — Plum : Suspect 3
    # ─────────────────────────────────────────────────────────────────────────
    "Plum : Suspect 3": [
        {
            "text": "PL-01: Calculate the walking time from Griffith South Bank campus to Moo Moo restaurant. What is the earliest Plum could have arrived if he left immediately after the argument ended at 11:55 am?",
            "type": "time_blocks",
            "required": True,
            "points": 75,
            "expected_answer": "12:18:00",
            "answer_type": "partial",
            "instructions": "Enter the earliest possible arrival time as HH:MM:SS (24-hour format).",
            "hint": "Use Google Maps walking directions from Griffith University South Bank to Moo Moo the Wine Bar + Grill, Brisbane. Add the walking time to 11:55 am.",
        },
        {
            "text": "PL-02a: Plot Plum's 12:23 pm GPS location and Green's 12:23 pm location on the same map. Does Plum's route pass within 100 metres of Green's location at that time?",
            "type": "single_select",
            "required": True,
            "points": 50,
            "expected_answer": "No",
            "answer_type": "multiple_choice",
            "options": ["Yes", "No"],
            "instructions": "Select Yes or No.",
            "hint": "Plum's 12:23 pm coordinates are in Plum_071.jpg. Green's 12:23 pm coordinates are in green_018.jpeg. Plot both on the same Google Maps view and measure the distance.",
        },
        {
            "text": "PL-02b: How many minutes would it take for Plum to walk from his 12:23 pm location to Green's 12:23 pm location?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "14",
            "answer_type": "numeric",
            "tolerance": 1.0,
            "instructions": "Enter the walking time in digits (minutes).",
            "hint": "Use Google Maps walking directions between the two coordinates identified in PL-02a.",
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    # Section 5 — Mustard : Suspect 4
    # ─────────────────────────────────────────────────────────────────────────
    "Mustard : Suspect 4": [
        {
            "text": "M-01: Plot Mustard's first seven photos in sequence on Google Maps. What form of transport is he using?",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "Ferry",
            "answer_type": "partial",
            "instructions": "Enter the mode of transport (e.g. Bus,Train etc.).",
            "hint": "Extract GPS from Mustard's first seven photos and plot them in order on Google Maps. The path follows the Brisbane River — check what public transport runs along that route.",
        },
        {
            "text": "M-02: Find the photo taken immediately before the City Hall photos and the first City Hall photo. How many minutes does the metadata allow between those two GPS locations?",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "1",
            "answer_type": "partial",
            "instructions": "Enter the number of minutes (whole number in digits) the timestamps allow between the two photos.",
            "hint": "mustard_016 is taken near Alice St (the photo just before City Hall). mustard_017 is the first City Hall photo. Subtract their timestamps to find the time allowed.",
        },
        {
            "text": "M-03: After the City Hall photos, calculate the fastest possible travel time back to Mustard's next GPS location. How many minutes does the metadata allow for this return journey?",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "18",
            "answer_type": "numeric",
            "tolerance": 1.0,
            "instructions": "Enter the number of minutes (whole number) the timestamps allow for the return journey.",
            "hint": "mustard_021 is the last City Hall photo. mustard_023 is the next GPS-tagged photo after that. Subtract their timestamps and compare to the Google Maps walking time between those two coordinates.",
        },
        {
            "text": "M-04: Find Mustard's Instagram post from 10 May 2026 that claims to show City Hall. Does it match the date of the EXIF timestamp on his City Hall photos?",
            "type": "single_select",
            "required": True,
            "points": 75,
            "expected_answer": "Yes",
            "answer_type": "multiple_choice",
            "options": ["Yes", "No"],
            "instructions": "Select Yes or No.",
            "hint": "Find Mustard's Instagram account and locate his 10 May 2026 post showing City Hall. Compare the post date with the EXIF date on mustard_017 to mustard_021.",
        },
        {
            "text": "M-05: Check Mustard's LinkedIn education section. Does he list any elective or subject that would require photographing City Hall?",
            "type": "single_select",
            "required": True,
            "points": 100,
            "expected_answer": "No",
            "answer_type": "multiple_choice",
            "options": ["Yes", "No"],
            "instructions": "Select Yes or No.",
            "hint": "Find Mustard's LinkedIn profile (linked from his Instagram or by searching his name). Check the Education section and look at every subject or elective he lists.",
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    # Section 6 — Cross-Reference: Connecting the Evidence
    # ─────────────────────────────────────────────────────────────────────────
    "Cross-Reference : Connecting the Evidence": [
        {
            "text": "CR-01a: Find every photo across all five camera rolls taken between 11:45:00 am and 11:45:40 am. How many photos are there in total?",
            "type": "text",
            "required": True,
            "points": 50,
            "expected_answer": "7",
            "answer_type": "exact",
            "instructions": "Enter the total number of photos from all five rolls within that 40-second window.",
            "hint": "Filter each of the five camera rolls (Green, White, Mustard, Peacock, Plum) for photos with EXIF timestamps between 11:45:00 am and 11:45:40 am on 10 May 2026.",
        },
        {
            "text": "CR-01b: What single location do all those photos share?",
            "type": "text",
            "required": True,
            "points": 125,
            "expected_answer": "Griffith South Bank",
            "answer_type": "partial",
            "instructions": "Enter the name of the location (e.g. suburb, campus, or building name).",
            "hint": "Extract GPS from the photos identified in CR-01a and reverse geocode them on Google Maps. They should all cluster around the same campus location.",
        },
        {
            "text": "CR-02a: Plot all suspects' GPS locations between 12:15 pm and 12:35 pm, plus Green's last known location, on the same map. Which suspect's photos place them closest to Green?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "Mustard",
            "answer_type": "partial",
            "instructions": "Enter the suspect's last name.",
            "hint": "Use maps.co or Google Maps to plot GPS coordinates from all five rolls between 12:15 pm and 12:35 pm. Green's last known location is in green_016 (12:25:55 pm). Compare each suspect's closest coordinate to that point.",
        },
        {
            "text": "CR-02b: What is the approximate distance in metres between that suspect's closest photo and Green's last known location?",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "177.5",
            "answer_type": "numeric",
            "tolerance": 5.0,
            "instructions": "Enter the approximate distance in metres.",
            "hint": "Use calculator.net distance calculator or Google Maps to measure between the closest suspect's GPS coordinate (mustard_023) and Green's last known GPS (green_016).",
        },
        {
            "text": "CR-03: Using Google Maps, calculate the walking time in minutes from the Alice Street bus stop to Green's last known GPS location.",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "10",
            "answer_type": "numeric",
            "tolerance": 1.0,
            "instructions": "Enter the walking time in digits (minutes).",
            "hint": "Search 'Alice Street bus stop Brisbane' on Google Maps and get walking directions to Green's last known coordinates: -27.479117, 153.028581.",
        },
        {
            "text": "CR-04: The threatening DM directed Green to a specific what3words location. Using any available tools, is that location on any of the suspects' known routes that day? Name the suspect(s).",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "(?i)(?:mustard|plum)",
            "answer_type": "regex",
            "instructions": "Enter one or both suspect names whose routes pass through or near that location.",
            "hint": "The what3words address from the threatening DM is 'incomes.asleep.clues'. Look it up on what3words.com, then compare its location against each suspect's GPS route for the day.",
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    # Final Section : Final Accusation: Who Killed Mr Green?
    # ─────────────────────────────────────────────────────────────────────────
    "Final Accusation : Who Killed Mr Green?": [
        {
            "text": "BQ-01a: Identify the suspect who sent the threatening DM to Green.",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "Mustard",
            "answer_type": "partial",
            "instructions": "Enter the suspect's full name or last name.",
            "hint": "Search for the Instagram account 'sile.ntelephant'. Look at who that account follows — an account that exists solely to follow the victim and one other person is a strong indicator.",
        },
        {
            "text": "BQ-01b: Name the two platforms where evidence linking the suspect to the account 'sile.ntelephant' can be found.",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "(?i)(?=.*instagram)(?=.*linkedin)",
            "answer_type": "regex",
            "instructions": "Enter both platform names, comma-separated (e.g. 'platform1, platform2').",
            "hint": "You found the account on Instagram. Now check the LinkedIn profile of the suspect identified in BQ-01a — look at their bio links and posts for a connection to the sile.ntelephant account.",
        },
        {
            "text": "BQ-02a: One suspect's metadata contains evidence that has been tampered with. Which suspect is it?",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "Mustard",
            "answer_type": "partial",
            "instructions": "Enter the suspect's full name or last name.",
            "hint": "Review your findings from M-02: which suspect's consecutive photos had an impossible timestamp gap? Who had the technical knowledge and motive to alter metadata?",
        },
        {
            "text": "BQ-02b: Which specific photo files from that suspect's roll were affected by the tampering? (Name one or more files)",
            "type": "multi_select",
            "required": True,
            "points": 75,
            "expected_answer": "mustard_017",
            "answer_type": "multiple_select",
            "options": ["mustard_017", "mustard_018", "mustard_019", "mustard_020", "mustard_021"],
            "instructions": "Enter one or more file names (e.g. mustard_017, mustard_018). The affected files are consecutive in the roll.",
            "hint": "The tampered files are the City Hall photos identified in M-02 and M-03. They all share the same manipulated timestamp window.",
        },
        {
            "text": "BQ-02c: What technique did you use to identify the metadata tampering?",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "metadata ",
            "answer_type": "partial",
            "instructions": "Describe the OSINT technique used (e.g. the type of analysis performed).",
            "hint": "The technique involves comparing EXIF timestamps against physical travel times calculated with Google Maps. This is a standard digital forensics approach.",
        },
        {
            "text": "BQ-03a: Which suspect has the weakest alibi?",
            "type": "text",
            "required": True,
            "points": 100,
            "expected_answer": "Mustard",
            "answer_type": "partial",
            "instructions": "Enter the suspect's full name or last name.",
            "hint": "Consider which suspect's alibi has been disproven by both impossible travel time (M-02) and GPS location evidence placing them near the scene.",
        },
        {
            "text": "BQ-03b: Name the file (or files) from that suspect's camera roll that contradict their claimed location on 10 May 2026.",
            "type": "text",
            "required": True,
            "points": 75,
            "expected_answer": "mustard_022",
            "answer_type": "partial",
            "instructions": "Enter one or both contradicting file names (e.g. mustard_XXX). One is from the City Hall sequence; the other is an accidental recording.",
            "hint": "File 1 is from the impossible-timestamp gap found in M-02 (a City Hall photo). File 2 is the accidental pocket video in Mustard's roll that reveals his true GPS location.",
        },
        {
            "text": "BQ-04a: Who killed Mr Green? Enter their full name.",
            "type": "text",
            "required": True,
            "points": 150,
            "expected_answer": "Mark Mustard",
            "answer_type": "partial",
            "instructions": "Enter the killer's full name.",
            "hint": "Synthesise all evidence: the threatening DM sender, the tampered metadata, the impossible alibi, and the accidental video placing them near Green's last known location.",
        },
        {
            "text": "BQ-04b: During which time window did the murder most likely occur?",
            "type": "single_select",
            "required": True,
            "points": 100,
            "expected_answer": "12:30pm to 12:33pm",
            "answer_type": "multiple_choice",
            "options": [
                "12:02pm to 12:04pm",
                "12:30pm to 12:33pm",
                "12:34pm to 12:37pm",
            ],
            "instructions": "Select the most likely time window based on the video and GPS evidence.",
            "hint": "Green's final video (green_017) occurs around 12:31 pm near the what3words location. The accidental pocket video places the killer walking toward that location around 12:22 pm — approximately 4 minutes away.",
        },
    ],
}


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


def load_section(challenge_title: str, questions_data: list) -> None:
    CtfDB.init()
    with CtfDB.session() as session:
        challenge = session.exec(
            select(Challenge).where(Challenge.title == challenge_title)
        ).first()

        if not challenge:
            print(f"  SKIP — challenge '{challenge_title}' not found in DB.")
            return

        # Replace existing questions for this challenge
        existing = session.exec(
            select(Question).where(Question.challenge_id == challenge.id)
        ).all()
        for q in existing:
            session.delete(q)
        session.commit()

        for i, q in enumerate(questions_data, 1):
            question = build_question(
                challenge_id=challenge.id,
                question_text=q["text"],
                question_type=q.get("type", "text"),
                required=q.get("required", True),
                points=q.get("points", 10),
                order=i,
                expected_answer=q["expected_answer"],
                answer_type=q["answer_type"],
                options=q.get("options"),
                case_sensitive=q.get("case_sensitive", False),
                tolerance=q.get("tolerance"),
                instructions=q.get("instructions"),
                hint=q.get("hint"),
                hint_unlock_attempts=q.get("hint_unlock_attempts", 3),
            )
            session.add(question)

        session.commit()
        total = sum(q.get("points", 10) for q in questions_data)
        print(f"  OK  '{challenge_title}' — {len(questions_data)} questions, {total} pts")


def main() -> None:
    print("Loading murder mystery questions...")
    for title, questions in MURDER_MYSTERY_QUESTIONS.items():
        load_section(title, questions)
    print("Done.")


if __name__ == "__main__":
    main()
