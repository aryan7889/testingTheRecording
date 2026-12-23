"""Step C: word numbers -> times -> a piece of the original recording."""
import config
import llm
import transcribe


def speech_times(words, start_word, end_word):
    """Start of the first timed word and end of the last timed word, or None."""
    timed = [w for w in words[start_word:end_word + 1] if transcribe.is_timed(w)]
    return (timed[0]["start"], timed[-1]["end"]) if timed else None


def complete_sentences(words, points, first, last):
    """Stretch each range to whole sentences, so a clip never begins or ends halfway.
    A range never grows into another point's words, and keeps its size if it would get too long."""
    for p in points:
        start, end = p["start_word"], p["end_word"]
        if not first <= start <= end <= last:
            continue  # check_range will report it
        taken = {i for q in points if q is not p for i in range(q["start_word"], q["end_word"] + 1)}
        while start > first and start - 1 not in taken and not transcribe.ends_sentence(words[start - 1]):
            start -= 1
        if p["start_word"] - start > config.MAX_STRETCH_WORDS:
            start = p["start_word"]  # no sentence end nearby, for example no punctuation
        while end < last and end + 1 not in taken and not transcribe.ends_sentence(words[end]):
            end += 1
        if end - p["end_word"] > config.MAX_STRETCH_WORDS:
            end = p["end_word"]
        times = speech_times(words, start, end)
        if times and times[1] - times[0] <= config.MAX_CLIP_SECONDS:
            p["start_word"], p["end_word"] = start, end


def check_range(words, start_word, end_word, label, first, last):
    """Reject a word range that cannot become a clip or leaves the part first-last."""
    if not first <= start_word <= end_word <= last:
        raise llm.InvalidAnswer(f"{label}: words {start_word}-{end_word} are not a valid range; "
                                f"use {first} to {last}, start first")
    count = end_word - start_word + 1
    if count < config.MIN_CLIP_WORDS:
        raise llm.InvalidAnswer(f"{label}: {count} words are too few to be a complete thought; use a wider range")
    times = speech_times(words, start_word, end_word)
    if times is None:
        raise llm.InvalidAnswer(f"{label}: no word in {start_word}-{end_word} has a time; use a wider range")
    if times[1] - times[0] > config.MAX_CLIP_SECONDS:
        raise llm.InvalidAnswer(f"{label}: words {start_word}-{end_word} are {count} words and "
                                f"{times[1] - times[0]:.1f} seconds; the limit is {config.MAX_CLIP_SECONDS} seconds. "
                                "Choose one shorter moment of at most 30 words")
