"""Runs the test one step at a time: python run.py --step setup"""
import argparse
import sys

import config
import transcribe


def step_setup(args):
    """Check the tools, the key and the two recordings before spending credits."""
    config.require_ffmpeg()
    print("FFmpeg: found")
    config.get_client()
    print("API key: present (value not shown, not tested yet)")
    recordings = config.find_recordings()
    lengths = {s: config.audio_seconds(p) for s, p in recordings.items()}
    for speaker, path in recordings.items():
        print(f"{speaker}: {path.name}, {lengths[speaker]:.1f} seconds")
    if lengths["dadi"] <= config.MIN_DADI_SECONDS:
        sys.exit("Dadi's recording must be longer than 30 seconds. Please record it again, slowly.")
    print("Setup OK")


def step_transcribe(args):
    """Step A: words with times for both speakers."""
    recordings = config.find_recordings()
    transcripts = transcribe.get_transcripts(recordings, fresh=args.fresh)
    for speaker, words in transcripts.items():
        timed = sum(transcribe.is_timed(w) for w in words)
        print(f"\n=== {speaker}: {len(words)} words, {timed} with times ({timed / len(words):.0%}) ===")
        for i, w in enumerate(words):
            time = f"{w['start']:6.2f} - {w['end']:6.2f}" if transcribe.is_timed(w) else "   no time    "
            print(f"[{i:3}] {time}  {w['text']}")
        print("\n" + " ".join(w["text"] for w in words))


STEPS = {"setup": step_setup, "transcribe": step_transcribe}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", choices=STEPS, required=True)
    parser.add_argument("--fresh", action="store_true", help="ignore saved results and call the API again")
    args = parser.parse_args()
    STEPS[args.step](args)
