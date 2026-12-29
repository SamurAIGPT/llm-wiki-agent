import tempfile
import unittest
from pathlib import Path

import tools.refresh as refresh
from tools._utils import sha256


class RefreshCacheRoundTripTest(unittest.TestCase):
    def test_unchanged_source_is_not_stale_after_refresh(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw_dir = root / "raw"
            sources_dir = root / "wiki" / "sources"
            raw_dir.mkdir()
            sources_dir.mkdir(parents=True)

            raw_path = raw_dir / "doc.md"
            raw_path.write_text("hello world", encoding="utf-8")
            (sources_dir / "doc.md").write_text(
                "---\nsource_file: raw/doc.md\n---\nbody\n", encoding="utf-8"
            )

            original = (refresh.REPO_ROOT, refresh.RAW_DIR, refresh.SOURCES_DIR, refresh.REFRESH_CACHE)
            refresh.REPO_ROOT = root
            refresh.RAW_DIR = raw_dir
            refresh.SOURCES_DIR = sources_dir
            refresh.REFRESH_CACHE = root / "graph" / ".refresh_cache.json"
            try:
                # Never ingested yet, so the source must be reported stale.
                self.assertEqual(len(refresh.find_stale_sources()), 1)

                # Same value refresh.py stores after a successful re-ingest.
                refresh.save_refresh_cache(
                    {str(raw_path): sha256(raw_path.read_text(encoding="utf-8"))}
                )

                # Unchanged source must now be considered fresh.
                self.assertEqual(len(refresh.find_stale_sources()), 0)

                # A real change must still be detected.
                raw_path.write_text("hello world, edited", encoding="utf-8")
                self.assertEqual(len(refresh.find_stale_sources()), 1)
            finally:
                refresh.REPO_ROOT, refresh.RAW_DIR, refresh.SOURCES_DIR, refresh.REFRESH_CACHE = original


if __name__ == "__main__":
    unittest.main()
