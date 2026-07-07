import sys
import unittest
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from core.skill_usage import (
    format_skill_help,
    get_skill_examples,
    get_skill_usage_summary,
    list_skill_ids,
)


class SkillUsageTest(unittest.TestCase):
    def test_list_skill_ids_includes_folder_skills(self) -> None:
        skill_ids = list_skill_ids()
        self.assertIn("query_oracle_db", skill_ids)
        self.assertIn("daily_work_summary", skill_ids)
        self.assertIn("weekly_report", skill_ids)

    def test_query_oracle_db_examples(self) -> None:
        examples = get_skill_examples("query_oracle_db")
        self.assertTrue(any("sql=" in item for item in examples))

    def test_daily_work_summary_examples_from_skill_md(self) -> None:
        examples = get_skill_examples("daily_work_summary")
        self.assertIn("/skill daily_work_summary", examples)

    def test_usage_summary_returns_first_example(self) -> None:
        summary = get_skill_usage_summary("weekly_report")
        self.assertTrue(summary.startswith("/skill weekly_report"))

    def test_format_skill_help_contains_description_and_params(self) -> None:
        text = format_skill_help("query_oracle_db")
        self.assertIn("query_oracle_db", text)
        self.assertIn("sql", text)
        self.assertIn("사용 예:", text)


if __name__ == "__main__":
    unittest.main()
