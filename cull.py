import argparse
import os
import re
import shutil
import sys

EXIT_SUCCESS = 0
EXIT_ERROR = 1

R_STARS = re.compile(".*STARS_([0-9]+)[^0-9].*")
R_RMSAC = re.compile(".*RMSAC_([.0-9]+)[^.0-9].*")


def parse_metrics(filename):
    """Return (stars, rmsac) from a filename, or None if either is missing."""
    m_stars = R_STARS.match(filename)
    m_rmsac = R_RMSAC.match(filename)
    if m_stars is None or m_rmsac is None:
        return None
    try:
        return int(m_stars.group(1)), float(m_rmsac.group(1))
    except ValueError:  # e.g. "RMSAC_1.2.3_"
        return None


def should_reject(stars, rmsac, stars_min, rmsac_max):
    return stars < stars_min or rmsac > rmsac_max


def scan_dir(dirpath):
    """Return {filename: (stars, rmsac)} for the fits files in dirpath.

    Fits files whose name lacks the metrics are skipped with a warning.
    """
    metrics = {}
    for filename in os.listdir(dirpath):
        if "fits" not in filename:
            continue
        parsed = parse_metrics(filename)
        if parsed is None:
            print(f"Skipping '{filename}': no STARS_/RMSAC_ values.", file=sys.stderr)
            continue
        metrics[filename] = parsed
    return metrics


def reject_files(dirpath, metrics, stars_min, rmsac_max, rejectdir):
    count = 0
    for filename, (stars, rmsac) in metrics.items():
        if should_reject(stars, rmsac, stars_min, rmsac_max):
            count += 1
            target = os.path.join(rejectdir, dirpath)
            os.makedirs(target, exist_ok=True)
            shutil.move(os.path.join(dirpath, filename), os.path.join(target, filename))
    return count


def ask_stars_min():
    """Prompt for the minimum star count; None when the answer is not a number."""
    answer = input("Minimum stars to keep: ")
    if not answer:
        return 0
    try:
        return int(answer)
    except ValueError:
        return None


def cull_dir(dirpath, rmsac_max, rejectdir):
    metrics = scan_dir(dirpath)
    if not metrics:
        return
    stars = [s for s, _ in metrics.values()]
    rmsacs = [r for _, r in metrics.values()]
    print("==============================")
    print(f"Images found in '{dirpath}'.")
    print(f"RMSAC values: min={min(rmsacs)}, max={max(rmsacs)}")
    print(f"Star counts:  min={min(stars)}, max={max(stars)}")
    stars_min = ask_stars_min()
    if stars_min is None:
        print("Not a number, skipping this directory.", file=sys.stderr)
        return
    count = reject_files(dirpath, metrics, stars_min, rmsac_max, rejectdir)
    print("------------------------------")
    print(f"Rejected file count: {count}")
    print("==============================")


def main(argv=None):
    parser = argparse.ArgumentParser(description="initial culling of files logs as prometheus metrics.")
    parser.add_argument("--max_rmsac", type=float, default=1.0, help="rmsac above this is rejected")
    parser.add_argument("--rejectdir", type=str, required=True, help="directory for rejected images")
    args = parser.parse_args(argv)

    for dirpath, _, _ in os.walk(f".{os.sep}"):
        cull_dir(dirpath, args.max_rmsac, args.rejectdir)
    return EXIT_SUCCESS


if __name__ == '__main__':
    sys.exit(main())
