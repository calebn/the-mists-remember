"""Check the generated identity atlas stays tied to its registry and artwork."""

import html
import os
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

import identity
import identity_cards
import scene_review


class AtlasParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.section_ids = []
        self.index_links = []
        self.image_sources = []
        self.full_size_links = []
        self._in_index = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "nav" and attrs.get("aria-label") == "Character index":
            self._in_index = True
        elif tag == "nav" and self._in_index:
            self._in_index = False
        if tag == "section" and "id" in attrs:
            self.section_ids.append(attrs["id"])
        if tag == "a" and self._in_index and attrs.get("href", "").startswith("#"):
            self.index_links.append(attrs["href"][1:])
        if tag == "img" and attrs.get("src"):
            self.image_sources.append(attrs["src"])
        if tag == "a" and attrs.get("target") == "_blank" and attrs.get("href"):
            self.full_size_links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "nav":
            self._in_index = False


class IdentityCardsTest(unittest.TestCase):
    def test_ru_uses_upturned_horn_study(self):
        ru = identity.registry()["Ru"]
        self.assertIn("Art/Models/Rigid/Ru upturn v2/Turnaround.png", ru["references"])
        self.assertNotIn("Art/Models/Rigid/Turnaround.png", ru["references"])
        self.assertIn("upturned", ru["traits"]["horns"]["guide"])

    def test_generated_atlas_tracks_registry_traits_art_and_anchors(self):
        output = scene_review.ROOT / "Art/Characters/Identity.html"
        generated = output.read_text(encoding="utf-8")
        records = identity.registry()
        self.assertEqual(
            generated, identity_cards.render(records, scene_review.ROOT, output)
        )

        parsed = AtlasParser()
        parsed.feed(generated)
        expected_names = list(records)
        self.assertEqual(parsed.section_ids, expected_names)
        self.assertEqual(parsed.index_links, expected_names)
        party = {"Wulfric", "Ru", "Aethelgard", "Regnor", "Garrik", "Krustus", "VI"}
        dancers = {f"Reel{role}{pair}" for pair in range(1, 5) for role in ("Cap", "Hem")}
        self.assertTrue((party | dancers).issubset(parsed.section_ids))

        linked_images = {unquote(url) for url in parsed.image_sources}
        linked_full_size = {unquote(url) for url in parsed.full_size_links}
        expected_refs = set()
        for record in records.values():
            for reference in record["references"]:
                path = (scene_review.ROOT / reference).resolve()
                self.assertTrue(path.is_file(), reference)
                rel = Path(os.path.relpath(path, output.parent)).as_posix()
                expected_refs.add(rel)
            for key, trait in record["traits"].items():
                for exact_text in (key, trait["value"], trait["guide"]):
                    self.assertIn(html.escape(exact_text), generated)
        self.assertEqual(linked_images, expected_refs)
        self.assertEqual(linked_full_size, expected_refs)


if __name__ == "__main__":
    unittest.main()
