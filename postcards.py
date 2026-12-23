"""Step B: 3 to 5 short points per person, each linked to the words it came from."""
from concurrent.futures import ThreadPoolExecutor

import clips
import config
import llm
import prompts
import transcribe


def schema(low, high):
    # "point" stays first. Asking for the word numbers first gave worse ranges
    # and some false sentences in our tests.
    fields = {"point": {"type": "string"}, "start_word": {"type": "integer"}, "end_word": {"type": "integer"}}
    point = {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}
    points = {"type": "array", "minItems": low, "maxItems": high, "items": point}
    return {"type": "object", "properties": {"points": points}, "required": ["points"],
            "additionalProperties": False}


def check_points(answer, words, low, high, first, last):
    """Raise InvalidAnswer, with a reason the LLM can act on, if any rule is broken."""
    points = answer["points"]
    if not low <= len(points) <= high:
        raise llm.InvalidAnswer(f"there are {len(points)} points, but there must be {low} to {high}")
    for number, p in enumerate(points, 1):
        if len(p["point"].split()) < 3:  # catches "" and "..."
            raise llm.InvalidAnswer(f"point {number} is not a real sentence")
        if any("\u0900" <= c <= "\u097f" for c in p["point"]):
            raise llm.InvalidAnswer(f"point {number} is in Hindi; write the sentence in simple English")
        clips.check_range(words, p["start_word"], p["end_word"], f"point {number}", first, last)
    ordered = sorted(points, key=lambda p: p["start_word"])
    for a, b in zip(ordered, ordered[1:]):
        if b["start_word"] <= a["end_word"]:
            raise llm.InvalidAnswer(f"ranges {a['start_word']}-{a['end_word']} and "
                                    f"{b['start_word']}-{b['end_word']} overlap; each point needs its own words")


def _ask_points(client, speaker, words, count, low, high, first, last):
    system = prompts.POSTCARD_SYSTEM.format(count=count)
    user = prompts.POSTCARD_USER.format(name=prompts.NAMES[speaker],
                                        transcript=transcribe.numbered(words, first, last))
    return llm.ask(client, system, user, schema(low, high),
                   lambda answer: check_points(answer, words, low, high, first, last))["points"]


def make_postcard(client, speaker, words):
    if len(words) <= config.LONG_STORY_WORDS:
        return _ask_points(client, speaker, words, prompts.WHOLE_STORY, 3, 5, 0, len(words) - 1)
    # In long stories the LLM mostly used the beginning and squeezed many events into one point.
    # One point from each part covers the whole story. The parts run at the same time.
    with ThreadPoolExecutor() as pool:
        jobs = [pool.submit(_ask_points, client, speaker, words, prompts.ONE_PART, 1, 1, first, last)
                for first, last in transcribe.split_story(words, config.PARTS)]
        return [job.result()[0] for job in jobs]


def make_postcards(client, transcripts):
    """Each person's card is made only from their own words."""
    with ThreadPoolExecutor() as pool:
        jobs = {s: pool.submit(make_postcard, client, s, words) for s, words in transcripts.items()}
        return {s: job.result() for s, job in jobs.items()}
