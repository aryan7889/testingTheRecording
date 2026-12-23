"""Step C: word numbers -> times -> a piece of the original recording."""
import config
import llm
import transcribe


def speech_times(words, start_word, end_word):
    """Start of the first timed word and end of the last timed word, or None."""
    timed = [w for w in words[start_word:end_word + 1] if transcribe.is_timed(w)]
    return (timed[0]["start"], timed[-1]["end"]) if timed else None


def check_range(words, start_word, end_word, label):
    """Reject a word range that cannot become a clip."""
    if not 0 <= start_word <= end_word < len(words):
        raise llm.InvalidAnswer(f"{label}: words {start_word}-{end_word} are not a valid range; "
                                f"use 0 to {len(words) - 1}, start first")
    times = speech_times(words, start_word, end_word)
    if times is None:
        raise llm.InvalidAnswer(f"{label}: no word in {start_word}-{end_word} has a time; use a wider range")
    if times[1] - times[0] > config.MAX_CLIP_SECONDS:
        raise llm.InvalidAnswer(f"{label}: the clip is {times[1] - times[0]:.1f} seconds; "
                                f"the limit is {config.MAX_CLIP_SECONDS}")
