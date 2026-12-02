"""Reading and writing the scores files in the public bucket."""

import gzip
import json


def load_previous(bucket, name):
    """The region's scores from the last run, or None on the very first run (no file yet). The file is the bot's
    only memory (the week's frozen calls, the lifeguard and buoy logs), so any other failure raises: the run
    stops, Cloud Run tries again, and the site keeps the last good file, rather than a fresh start being
    uploaded over the top."""
    from google.api_core.exceptions import NotFound
    from google.cloud import storage

    try:
        raw = storage.Client().bucket(bucket).blob(name).download_as_bytes()
    except NotFound:
        print(f"no previous {name}: past sessions start fresh")
        return None
    # Stored gzipped (see upload_scores); the client normally unzips it, but not if it's served as stored
    return json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)


def upload_scores(data, bucket, name):
    from google.cloud import storage

    blob = storage.Client().bucket(bucket).blob(name)
    blob.cache_control = "public, max-age=300"
    # Gzipped: about 14 times smaller (850 KB to 60 KB), and what's sent to every visitor is most of the bucket's
    # cost. Storage unzips it for anything that doesn't accept gzip
    blob.content_encoding = "gzip"
    blob.upload_from_string(gzip.compress(json.dumps(data).encode()), content_type="application/json")
    print(f"uploaded gs://{bucket}/{name}")
