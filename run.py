"""Runs the test one step at a time: python run.py --step setup"""
import argparse
import sys

import config


def step_setup():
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


STEPS = {"setup": step_setup}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", choices=STEPS, required=True)
    STEPS[parser.parse_args().step]()
