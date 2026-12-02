"""Recreate the cold 128K v1.0.6 prose request from the three original PG-19 books."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen


RESULTS = Path(__file__).resolve().parents[1] / "results"
BUCKET = "https://storage.googleapis.com/deepmind-gutenberg/test"
# Project Gutenberg book ID, immutable Google Cloud object generation, SHA-256.
BOOKS = (
    (34467, 1568646214303254, "32d9cc33391e172ebaf885e574b365ee9738fa0041537a5c8a9859e7d84b6181"),
    (35246, 1568646214040054, "4362445794452e6df50919837f9aa851539a11eaed673b8eb3ed613ac0b1a84b"),
    (36256, 1568646214645098, "84ec4641bc67f1c91c19be710e42f6009dec808e5f174fede2ef65d00e5d2a92"),
)
INTRO = "The following literary excerpts are reference material for the essay."
TASK = (
    "Write a sustained essay in polished prose about how the works above use setting, "
    "point of view, and the passage of time. Explain how these devices change the "
    "reader's attention and expectations. Use details from across the archive. "
    "Develop at least ten substantial sections and aim for more than 2500 words. "
    "Start directly with the essay."
)


def fetch_book(book_id, generation, expected_hash):
    url = f"{BUCKET}/{book_id}.txt?generation={generation}"
    with urlopen(url, timeout=30) as response:
        raw = response.read()
    if sha256(raw).hexdigest() != expected_hash:
        raise ValueError(f"PG-19 book {book_id} differs from the benchmark source")
    return raw.replace(b"\r\n", b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="destination request JSON file")
    output = parser.parse_args().output

    soldier, arne, captive = (fetch_book(*book) for book in BOOKS)
    # The original corpus shards split Arne at this byte after LF normalization.
    # Joining the shards inserted the same blank line as joining two books.
    pieces = (soldier, arne[:50724], arne[50724:], captive)
    excerpt = b"\n\n".join(pieces).decode("utf-8")[:494985]
    request = json.loads((RESULTS / "blackfury-stage44/request-template.json").read_bytes())
    request["model"] = "blackfury-beta"
    request["messages"] = [{"role": "user", "content": "\n\n".join((INTRO, excerpt, TASK))}]

    normalized = {key: value for key, value in request.items() if key != "model"}
    canonical = json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode()
    digest = sha256(canonical).hexdigest()
    comparison = json.loads((RESULTS / "blackfury-v1.0.6/full-window-comparison.json").read_bytes())
    if digest != comparison["workloads"]["prose"]["request_sha256_excluding_model"]:
        raise ValueError(f"Reconstructed request differs from the recorded benchmark: {digest}")
    output.write_bytes(json.dumps(request, ensure_ascii=False, separators=(",", ":")).encode())
    print(f"{output}  SHA-256 excluding model: {digest}")


if __name__ == "__main__":
    main()
