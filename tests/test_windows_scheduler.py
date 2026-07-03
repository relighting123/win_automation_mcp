import unittest
from unittest.mock import MagicMock, patch

from core import windows_scheduler as sched


class WindowsSchedulerTest(unittest.TestCase):
    def test_validate_time(self) -> None:
        self.assertTrue(sched._validate_time_hhmm("18:00"))
        self.assertFalse(sched._validate_time_hhmm("25:00"))

    @patch.object(sched, "is_windows_scheduler_available", return_value=False)
    def test_register_not_windows(self, _mock: MagicMock) -> None:
        result = sched.register_preset_task("daily", time_hhmm="18:00")
        self.assertFalse(result["success"])

    @patch.object(sched, "_run_schtasks")
    @patch.object(sched, "is_windows_scheduler_available", return_value=True)
    @patch.object(sched, "_build_tr_command", return_value='cmd /c echo test')
    def test_register_daily(self, _tr: MagicMock, _win: MagicMock, mock_run: MagicMock) -> None:
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        result = sched.register_preset_task("daily", time_hhmm="18:00")
        self.assertTrue(result["success"])
        self.assertEqual(result["task_name"], "chatRTD-DailySummary")

    @patch.object(sched, "_run_schtasks")
    @patch.object(sched, "is_windows_scheduler_available", return_value=True)
    def test_list_tasks_strips_leading_backslash(self, _win: MagicMock, mock_run: MagicMock) -> None:
        # 실제 schtasks /Query /FO CSV /NH 는 루트 작업 이름을 "\TaskName" 형태로 반환한다.
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=(
                '"\\chatRTD-DailySummary","7/4/2026 6:00:00 PM","Ready"\r\n'
                '"\\SomeOtherTask","N/A","Ready"\r\n'
            ),
            stderr="",
        )
        tasks = sched.list_chatrtd_tasks()
        self.assertEqual([t.name for t in tasks], ["chatRTD-DailySummary"])


if __name__ == "__main__":
    unittest.main()
