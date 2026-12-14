import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "ste-lint.py"
spec = importlib.util.spec_from_file_location("ste_lint", SCRIPT)
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


class StripCodeTests(unittest.TestCase):
    def test_fenced_block_is_removed(self):
        text = "Before.```\nUtilize this seamless code.\n```After."
        self.assertEqual(lint.strip_code(text).split(), ["Before.", "After."])

    def test_inline_code_is_removed(self):
        self.assertEqual(lint.strip_code("Run `make test` now.").split(), ["Run", "now."])


class SentenceTests(unittest.TestCase):
    def test_heading_and_list_markers_are_stripped(self):
        text = "# Title\n- First item here.\n1. Second item here.\n"
        self.assertEqual(
            lint.sentences(text),
            ["Title", "First item here.", "Second item here."],
        )

    def test_sentences_split_after_terminal_punctuation(self):
        text = "Use the tool. Turn the switch! Does it stop?"
        self.assertEqual(
            lint.sentences(text),
            ["Use the tool.", "Turn the switch!", "Does it stop?"],
        )

    def test_blank_lines_are_skipped(self):
        self.assertEqual(lint.sentences("\n\nHello world.\n\n"), ["Hello world."])


class WordCountTests(unittest.TestCase):
    def test_hyphenated_and_slashed_words_count_once(self):
        self.assertEqual(lint.wc("a well-known state-of-the-art tool and/or method"), 6)

    def test_numbers_and_contractions_count(self):
        self.assertEqual(lint.wc("Do not add 42 don'ts here."), 6)


class CountCiTests(unittest.TestCase):
    def test_matches_phrases_case_insensitively(self):
        count, hits = lint.count_ci("Utilize the tool. UTILIZE it.", ["utilize"])
        self.assertEqual(count, 2)
        self.assertEqual(hits, ["utilize", "utilize"])

    def test_whole_word_only(self):
        count, hits = lint.count_ci("The utilizer utilizes tools.", ["utilize"])
        self.assertEqual(count, 0)
        self.assertEqual(hits, [])


class LintTests(unittest.TestCase):
    def test_clean_text_has_no_violations(self):
        result = lint.lint("Use the tool. Turn the switch. The switch stops the motor.")
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["sentences"], 3)
        self.assertEqual(result["words"], 11)

    def test_banned_and_marketing_words_are_counted(self):
        result = lint.lint(
            "Utilize the seamless tool in order to leverage the cutting-edge platform."
        )
        self.assertEqual(result["violations"]["banned_word"], 3)
        self.assertEqual(result["violations"]["marketing_adjective"], 2)
        self.assertIn("utilize", result["sample_banned"])
        self.assertIn("in order to", result["sample_banned"])
        self.assertIn("seamless", result["sample_marketing"])

    def test_passive_voice_is_counted(self):
        result = lint.lint("The file is made by the tool.")
        self.assertEqual(result["violations"]["passive_voice"], 1)

    def test_contraction_is_counted(self):
        self.assertEqual(lint.lint("Don't use it.")["violations"]["contraction"], 1)
        self.assertEqual(lint.lint("Do not use it.")["violations"]["contraction"], 0)

    def test_long_sentence_is_counted(self):
        text = " ".join(["word"] * 21) + "."
        result = lint.lint(text)
        self.assertEqual(result["violations"]["long_sentence(>20w)"], 1)
        self.assertEqual(result["longest_sentence_words"], 21)

    def test_code_block_words_do_not_count(self):
        result = lint.lint("Use the tool.\n```\nUtilize seamless code here now.\n```\n")
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["words"], 3)


if __name__ == "__main__":
    unittest.main()
