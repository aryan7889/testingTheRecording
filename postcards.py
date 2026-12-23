"""Step B: 3 to 5 short points per person, each linked to the words it came from."""
from concurrent.futures import ThreadPoolExecutor

import clips
import llm
import prompts
import transcribe

SCHEMA = {
    "type": "object",
    "properties": {
        "points": {
            "type": "array",
            "minItems": 3,
            "maxItems": 5,
            "items": {
                "type": "object",
                "properties": {
                    # Keep this order. Asking for the word numbers first gave worse
                    # ranges and some false sentences in our tests.
                    "point": {"type": "string"},
                    "start_word": {"type": "integer"},
                    "end_word": {"type": "integer"},
                },
                "required": ["point", "start_word", "end_word"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["points"],
    "additionalProperties": False,
}


def check_postcard(answer, words):
    points = answer["points"]
    if not 3 <= len(points) <= 5:
        raise llm.InvalidAnswer(f"there are {len(points)} points, but there must be 3 to 5")
    for number, p in enumerate(points, 1):
        if len(p["point"].split()) < 3:  # catches "" and "..."
            raise llm.InvalidAnswer(f"point {number} is not a real sentence")
        if any("\u0900" <= c <= "\u097f" for c in p["point"]):
            raise llm.InvalidAnswer(f"point {number} is in Hindi; write the sentence in simple English")
        clips.check_range(words, p["start_word"], p["end_word"], f"point {number}")
    ordered = sorted(points, key=lambda p: p["start_word"])
    for a, b in zip(ordered, ordered[1:]):
        if b["start_word"] <= a["end_word"]:
            raise llm.InvalidAnswer(f"ranges {a['start_word']}-{a['end_word']} and "
                                    f"{b['start_word']}-{b['end_word']} overlap; each point needs its own words")


def make_postcard(client, speaker, words):
    user = prompts.POSTCARD_USER.format(name=prompts.NAMES[speaker], transcript=transcribe.numbered(words))
    answer = llm.ask(client, prompts.POSTCARD_SYSTEM, user, SCHEMA, lambda a: check_postcard(a, words))
    return answer["points"]


def make_postcards(client, transcripts):
    """Each person's card is made only from their own words."""
    with ThreadPoolExecutor() as pool:
        jobs = {s: pool.submit(make_postcard, client, s, words) for s, words in transcripts.items()}
        return {s: job.result() for s, job in jobs.items()}
