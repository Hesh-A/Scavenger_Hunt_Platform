"""
Challenge and flag-submission endpoints.
"""

import logging

from datetime import datetime
from typing import Tuple
import re

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app import countdown
from app.dependencies import get_current_member
from database import (
    Challenge,
    ChallengeCompletion,
    ChallengePublic,
    Member,
    Question,
    QuestionAnswer,
    QuestionPublic,
    QuestionSubmissionCreate,
    QuestionSubmissionResponse,
    Team,
    get_session,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/challenges", tags=["Challenges"])

STRICT_DATE_FORMAT = "%Y - %m - %d"
WRONG_ATTEMPT_PENALTY = 5


def parse_strict_date(value: str) -> datetime:
    """Parse date in strict YYYY - MM - DD format."""
    if not re.fullmatch(r"\d{4} - \d{2} - \d{2}", value):
        raise ValueError("Date must match YYYY - MM - DD")
    return datetime.strptime(value, STRICT_DATE_FORMAT)


def get_completed_challenge_ids(session: Session, team_id: int) -> set[int]:
    return {
        row.challenge_id
        for row in session.exec(
            select(ChallengeCompletion).where(ChallengeCompletion.team_id == team_id)
        ).all()
    }


def get_lock_status(challenge: Challenge, completed_ids: set[int], session: Session) -> tuple[bool, str | None]:
    prerequisite_id = challenge.prerequisite_challenge_id
    if prerequisite_id is None or prerequisite_id in completed_ids:
        return False, None

    prerequisite = session.get(Challenge, prerequisite_id)
    if prerequisite:
        return True, f"Complete '{prerequisite.title}' to unlock this section."
    return True, "Complete the prerequisite section to unlock this challenge."


def challenge_sort_key(challenge: Challenge) -> tuple[int, int | str]:
    """Sort numbered challenges by title number (e.g., Challenge 2 before Challenge 10)."""
    match = re.search(r"\d+", challenge.title)
    if match:
        return (0, int(match.group(0)))
    # Keep non-numbered titles after numbered ones, sorted alphabetically.
    return (1, challenge.title.lower())




# automarking logic
def validate_answer(question: Question, submitted_answer: str) -> Tuple[int, str]:

    """ 
    Takes a question and submitted answer, returns (points_awarded, status)
    
    Status codes:
    - "correct": Full points awarded
    - "incorrect": No points awarded
    - "empty_answer": No answer provided
    - "missing_expected_answer": Question is not configured for automarking
    - "invalid_answer_type": Unsupported validation type
    - "invalid_date_format": Date does not follow YYYY - MM - DD
    """
    if not submitted_answer.strip():
        return 0, "empty_answer"
    
    if not question.expected_answer:
        return 0, "missing_expected_answer"
    

    submitted = submitted_answer.strip()
    expected = question.expected_answer.strip()

    if question.answer_type == "exact":
        if question.case_sensitive:
            match = submitted == expected
        else:
            match = submitted.lower() == expected.lower()

        return (question.points, "correct") if match else (0, "incorrect")
    
    elif question.answer_type == "partial":

        if question.case_sensitive:
            match = (expected in submitted)
        else:
            match = (expected.lower() in submitted.lower())

        return (question.points, "correct") if match else (0, "incorrect")
    
    elif question.answer_type == "multiple_choice":
        # Expected answer contains options separated by |
        # Example: "flask|django|fastapi" accepts any of those

        valid_options = [option.strip() for option in expected.split("|")]

        if question.case_sensitive:
            match = submitted in valid_options
        else:
            match = submitted.lower() in [opt.lower() for opt in valid_options]


        return (question.points, "correct") if match else (0, "incorrect")

    elif question.answer_type == "multiple_select":
        # Submitted and expected values are pipe-separated selections.
        expected_values = [option.strip() for option in expected.split("|") if option.strip()]
        submitted_values = [option.strip() for option in submitted.split("|") if option.strip()]

        if not expected_values or not submitted_values:
            return 0, "incorrect"

        if question.case_sensitive:
            expected_set = set(expected_values)
            submitted_set = set(submitted_values)
        else:
            expected_set = {value.lower() for value in expected_values}
            submitted_set = {value.lower() for value in submitted_values}

        match = submitted_set == expected_set
        return (question.points, "correct") if match else (0, "incorrect")
    
    elif question.answer_type == "regex":
        # pattern matching

        try:
            flags = 0 if question.case_sensitive else re.IGNORECASE
            match = re.search(expected, submitted, flags) is not None
            return (question.points, "correct") if match else (0, "incorrect")
        except re.error:
             # Invalid regex pattern, fall back to exact matching
            return validate_answer(
                Question(**{**question.model_dump(), "answer_type": "exact"}), 
                submitted_answer
            )
        
    elif question.answer_type == "numeric":
        try:
            submitted_num = float(submitted)
            expected_num = float(expected)
            tolerance = question.tolerance if question.tolerance is not None else 0.0
            
            if abs(submitted_num - expected_num) <= tolerance:
                return (question.points, "correct")
            else:
                return 0, "incorrect"
        except ValueError:
            # Submitted answer is not a valid number
            return 0, "incorrect"

    elif question.answer_type == "date":
        try:
            submitted_date = parse_strict_date(submitted)
            expected_date = parse_strict_date(expected)
            return (question.points, "correct") if submitted_date == expected_date else (0, "incorrect")
        except ValueError:
            return 0, "invalid_date_format"
        
    else:
        return 0, "invalid_answer_type"

@router.get(
    "/",
    response_model=list[ChallengePublic],
    summary="List all challenges",
    description=(
        "Returns every challenge sorted by challenge number. "
        "The `solved` field is `true` when the authenticated team has already submitted the correct answer. "
    ),
)
def list_challenges(
    *,
    session: Session = Depends(get_session),
    member: Member = Depends(get_current_member),
    offset: int = Query(default=0, ge=0, description="Pagination offset"),
    limit: int = Query(default=50, ge=1, le=100, description="Max results to return"),
):
    all_challenges = session.exec(select(Challenge)).all()
    sorted_challenges = sorted(all_challenges, key=challenge_sort_key)
    challenges = sorted_challenges[offset : offset + limit]

    solved_ids = get_completed_challenge_ids(session, member.team_id)

    response: list[ChallengePublic] = []
    for challenge in challenges:
        locked, unlock_message = get_lock_status(challenge, solved_ids, session)
        response.append(
            ChallengePublic(
                id=challenge.id,
                title=challenge.title,
                points=challenge.points,
                difficulty=challenge.difficulty,
                description=challenge.description,
                category=challenge.category,
                solved=challenge.id in solved_ids,
                locked=locked,
                unlock_message=unlock_message,
            )
        )

    return response


@router.get(
    "/{challenge_id}/questions",
    response_model=list[QuestionPublic],
    summary="Get questions for a specific challenge",
    description="Returns all questions for a challenge, ordered by display order.",
)
def get_challenge_questions(
    challenge_id: int,
    session: Session = Depends(get_session),
    member: Member = Depends(get_current_member),
):
    challenge = session.get(Challenge, challenge_id)
    if not challenge:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Challenge not found.")

    solved_ids = get_completed_challenge_ids(session, member.team_id)
    locked, unlock_message = get_lock_status(challenge, solved_ids, session)
    if locked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=unlock_message)
    
    questions = session.exec(
        select(Question)
        .where(Question.challenge_id == challenge_id)
        .order_by(Question.order)
    ).all()
    
    return [
        QuestionPublic(
            id=q.id,
            question_text=q.question_text,
            question_type=q.question_type,
            instructions=q.instructions,
            required=q.required,
            points=q.points,
            order=q.order,
            answer_type=q.answer_type,
            options=q.options,
        )
        for q in questions
    ]


@router.post(
    "/{challenge_id}/submit-questions",
    response_model=QuestionSubmissionResponse,
    summary="Submit answers to challenge questions",
    description=(
        "Submit answers to questions for a specific challenge. "
        "Points are awarded based on which questions are answered. "
        "Each question has a specific point value."
    ),
    responses={
        200: {"description": "Answers submitted successfully"},
        401: {"description": "Not authenticated"},
        403: {"description": "Competition has ended or challenge already completed"},
        404: {"description": "Challenge not found"},
    },
)
def submit_questions(
    challenge_id: int,
    submission: QuestionSubmissionCreate,
    session: Session = Depends(get_session),
    member: Member = Depends(get_current_member),
):
    if not countdown.is_active():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The competition has ended — no further submissions are accepted.",
        )

    challenge = session.get(Challenge, challenge_id)
    if not challenge:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Challenge not found.")

    solved_ids = get_completed_challenge_ids(session, member.team_id)
    locked, unlock_message = get_lock_status(challenge, solved_ids, session)
    if locked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=unlock_message)

    # Check if team has already completed this challenge
    existing_completion = session.exec(
        select(ChallengeCompletion).where(
            ChallengeCompletion.challenge_id == challenge_id,
            ChallengeCompletion.team_id == member.team_id,
        )
    ).first()

    if existing_completion:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your team has already completed this challenge."
        )

    # Get all questions for this challenge
    questions = session.exec(
        select(Question).where(Question.challenge_id == challenge_id)
    ).all()

    if not questions:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No questions found for this challenge.")

    total_points_earned = 0
    total_penalty_applied = 0
    questions_answered = 0
    breakdown = []

    team = session.get(Team, member.team_id)

    # Process each submitted answer
    for question in questions:
        if question.id in submission.answers:
            answer_text = submission.answers[question.id]
            
            # Check if this question was already answered
            existing_answer = session.exec(
                select(QuestionAnswer).where(
                    QuestionAnswer.team_id == member.team_id,
                    QuestionAnswer.question_id == question.id,
                )
            ).first()
            
            if existing_answer and existing_answer.is_correct:
                breakdown.append({
                    "question_id": question.id,
                    "question_text": question.question_text,
                    "points_awarded": 0,
                    "max_points": question.points,
                    "status": "already_correct",
                    "submitted_answer": existing_answer.answer_text
                })
                continue

            _, validation_status = validate_answer(question, answer_text)
            cleaned_answer = answer_text.strip()

            if validation_status == "correct":
                existing_wrong_attempts = existing_answer.wrong_attempts if existing_answer else 0
                penalty_total = min(question.points, existing_wrong_attempts * WRONG_ATTEMPT_PENALTY)
                points_awarded = max(question.points - penalty_total, 0)

                previous_points = existing_answer.points_awarded if existing_answer else 0
                points_delta = max(points_awarded - previous_points, 0)

                if existing_answer:
                    existing_answer.answer_text = cleaned_answer
                    existing_answer.points_awarded = points_awarded
                    existing_answer.is_correct = True
                else:
                    session.add(
                        QuestionAnswer(
                            team_id=member.team_id,
                            question_id=question.id,
                            answer_text=cleaned_answer,
                            points_awarded=points_awarded,
                            wrong_attempts=0,
                            is_correct=True,
                        )
                    )

                if points_delta > 0:
                    total_points_earned += points_delta
                    questions_answered += 1
                    if team:
                        team.total_points += points_delta

                breakdown.append({
                    "question_id": question.id,
                    "question_text": question.question_text,
                    "points_awarded": points_awarded,
                    "max_points": question.points,
                    "status": "correct",
                    "submitted_answer": cleaned_answer,
                    "wrong_attempts": existing_wrong_attempts,
                    "penalty_total": penalty_total,
                })
            else:
                previous_wrong_attempts = existing_answer.wrong_attempts if existing_answer else 0
                updated_wrong_attempts = previous_wrong_attempts + 1

                previous_penalty_total = min(question.points, previous_wrong_attempts * WRONG_ATTEMPT_PENALTY)
                updated_penalty_total = min(question.points, updated_wrong_attempts * WRONG_ATTEMPT_PENALTY)
                penalty_this_attempt = max(updated_penalty_total - previous_penalty_total, 0)
                total_penalty_applied += penalty_this_attempt

                if existing_answer:
                    existing_answer.answer_text = cleaned_answer
                    existing_answer.points_awarded = 0
                    existing_answer.is_correct = False
                    existing_answer.wrong_attempts = updated_wrong_attempts
                else:
                    session.add(
                        QuestionAnswer(
                            team_id=member.team_id,
                            question_id=question.id,
                            answer_text=cleaned_answer,
                            points_awarded=0,
                            wrong_attempts=1,
                            is_correct=False,
                        )
                    )

                hint_text = None
                if question.hint and updated_wrong_attempts >= question.hint_unlock_attempts:
                    hint_text = question.hint

                breakdown.append({
                    "question_id": question.id,
                    "question_text": question.question_text,
                    "points_awarded": 0,
                    "max_points": question.points,
                    "status": validation_status,
                    "submitted_answer": cleaned_answer,
                    "wrong_attempts": updated_wrong_attempts,
                    "penalty_this_attempt": penalty_this_attempt,
                    "penalty_total": updated_penalty_total,
                    "hint": hint_text,
                })
        elif question.required:
            breakdown.append({
                "question_id": question.id,
                "question_text": question.question_text,
                "points_awarded": 0,
                "max_points": question.points,
                "status": "required_missing",
                "submitted_answer": ""
            })

    required_questions = [question for question in questions if question.required]
    required_ids = [question.id for question in required_questions]

    required_answers = (
        session.exec(
            select(QuestionAnswer).where(
                QuestionAnswer.team_id == member.team_id,
                QuestionAnswer.question_id.in_(required_ids),
            )
        ).all()
        if required_ids
        else []
    )

    correct_required_ids = {answer.question_id for answer in required_answers if answer.is_correct}
    all_required_correct = all(question_id in correct_required_ids for question_id in required_ids)

    # Mark challenge complete only when all required questions are correct.
    if all_required_correct:
        session.add(
            ChallengeCompletion(
                challenge_id=challenge.id,
                team_id=member.team_id,
                member_id=member.id,
            )
        )
        logger.info(
            "Challenge completed via questions: challenge=%s team_id=%s member=%s points=%d",
            challenge.title,
            member.team_id,
            member.name,
            total_points_earned,
        )

    session.commit()

    # Calculate total possible points
    total_possible_points = sum(q.points for q in questions)

    return QuestionSubmissionResponse(
        total_points_earned=total_points_earned,
        total_penalty_applied=total_penalty_applied,
        questions_answered=questions_answered,
        breakdown=breakdown,
        automarking_enabled=True,
        total_possible_points=total_possible_points,
    )
