"""Step A: turn each recording into words with start and end times."""
import hashlib
import json
import shutil
from concurrent.futures import ThreadPoolExecutor

import config

TRANSCRIPTS = config.OUTPUT / "transcripts"


def _fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_job(client, speaker, audio, folder):
    """One batch job per speaker, so two people's results can never be swapped."""
    job = client.speech_to_text_job.create_job(
        model=config.STT_MODEL, mode="transcribe", language_code=config.LANGUAGE,
        timestamp_granularity="word")
    print(f"{speaker}: job {job.job_id} created, uploading {audio.name}")
    job.upload_files(file_paths=[str(audio)])
    job.start()
    status = job.wait_until_complete()
    results = job.get_file_results()
    if status.job_state.lower() != "completed" or len(results["successful"]) != 1:
        raise RuntimeError(f"{speaker}: transcription failed: {status.job_state}, {results['failed']}")
    job.download_outputs(output_dir=str(folder))
    files = list(folder.glob("*.json"))
    if len(files) != 1:
        raise RuntimeError(f"{speaker}: expected 1 result file, got {[f.name for f in files]}")
    files[0].rename(folder / "raw.json")


def _get_words(speaker, audio, fresh):
    folder = TRANSCRIPTS / speaker
    raw_file, mark_file = folder / "raw.json", folder / "audio.sha256"
    mark = _fingerprint(audio)
    saved = raw_file.exists() and mark_file.exists() and mark_file.read_text() == mark
    if saved and not fresh:
        print(f"{speaker}: using saved transcript (no credits used)")
    else:
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        _run_job(config.get_client(), speaker, audio, folder)
        mark_file.write_text(mark)
    raw = json.loads(raw_file.read_text(encoding="utf-8"))
    if not raw.get("words"):
        raise RuntimeError(f"{speaker}: no 'words' list in the result. Keys: {list(raw)}")
    return raw["words"]


def get_transcripts(recordings, fresh=False):
    """Return {speaker: [word, ...]}. Saved results are reused unless fresh=True
    or the recording itself has changed. Both speakers run at the same time."""
    with ThreadPoolExecutor() as pool:
        jobs = {s: pool.submit(_get_words, s, audio, fresh) for s, audio in recordings.items()}
        return {s: job.result() for s, job in jobs.items()}


def is_timed(word):
    return word.get("start") is not None and word.get("end") is not None


def numbered(words):
    """Text for the LLM: [0]2012 [1]की [2]दिवाली ... with one sentence per line."""
    text = ""
    for i, w in enumerate(words):
        text += f"[{i}]{w['text']}" + ("\n" if w["text"].endswith(("।", "?", "!", ".")) else " ")
    return text.strip()
