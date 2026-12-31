"""Ask Claude how well a candidate fits a job."""

import logging

from anthropic import Anthropic, AnthropicError
from pydantic import ValidationError

from ats_api.config import settings
from ats_api.errors import BadAnswerError, UnavailableError
from ats_api.schemas import Candidate, Job, ScreeningResult

logger = logging.getLogger(__name__)

MODEL = "claude-opus-5-5"
# The most Claude may write. Its thinking counts too, so leave plenty of room.
MAX_TOKENS = 8000

SYSTEM_PROMPT = """\
You help a recruiter screen job applications.

Task: compare the candidate's CV with the job, and judge how well they fit.
The job is inside <job> tags and the CV is inside <cv> tags.

Scores:
5 = meets every requirement, with clear evidence in the CV
4 = meets most requirements, with only small gaps
3 = meets some requirements, but important ones are missing or unclear
2 = meets few requirements
1 = the CV does not match this job

Rules:
- Use only what the CV says. If something is not there, treat it as a gap.
- Do not guess, and ignore age, gender, nationality and religion.

Output:
- summary: two or three sentences that explain the score
- strengths: short points, each based on something in the CV
- gaps: short points, each a job requirement the CV does not show
"""


def build_message(*, job: Job, candidate: Candidate) -> str:
    """Put the job and the CV in tags. Claude does not need a name or an email."""
    return f"""\
<job>
Title: {job.title}
Description: {job.description}
</job>

<cv>
{candidate.profile}
</cv>"""


def screen(*, job: Job, candidate: Candidate) -> ScreeningResult:
    """Return Claude's opinion of one candidate for one job."""
    if settings.anthropic_api_key is None:
        raise UnavailableError(
            code="screening_unavailable", message="Screening is not set up"
        )
    client = Anthropic(
        api_key=settings.anthropic_api_key.get_secret_value(), timeout=60
    )
    try:
        response = client.messages.parse(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": build_message(job=job, candidate=candidate),
                }
            ],
            output_format=ScreeningResult,
        )
    except AnthropicError as exc:
        # No internet, a bad key, too many requests, or a problem at Anthropic.
        logger.error("Claude request failed: %s", exc)
        raise UnavailableError(
            code="screening_unavailable", message="Screening is not available right now"
        ) from exc
    except ValidationError as exc:
        # The answer did not fit ScreeningResult, for example because it was cut off.
        logger.error("Claude's answer did not match ScreeningResult")
        raise BadAnswerError(
            code="screening_failed", message="Screening gave an unusable answer"
        ) from exc

    logger.info(
        "Claude used %s input tokens and %s output tokens",
        response.usage.input_tokens,
        response.usage.output_tokens,
    )
    # "end_turn" means Claude finished. "max_tokens" = cut off, "refusal" = declined.
    if response.stop_reason != "end_turn" or response.parsed_output is None:
        logger.error("Claude stopped early: %s", response.stop_reason)
        raise BadAnswerError(
            code="screening_failed", message="Screening gave an unusable answer"
        )
    return response.parsed_output