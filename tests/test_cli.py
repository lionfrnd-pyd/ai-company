import unittest
from unittest.mock import patch, MagicMock
import main
from ai_company.coo import load_prompt, run_demo, build_coo


class CompanyTests(unittest.TestCase):
    def test_prompts(self):
        for role in ("coo", "strategy", "developer"):
            self.assertTrue(load_prompt(role).strip())
        with self.assertRaises(ValueError):
            load_prompt("../secret")

    def test_demo(self):
        text = run_demo("사업 검토")
        self.assertIn("사업 검토", text)
        self.assertIn("실제 AI 또는 API 호출 없음", text)

    def test_cli_demo(self):
        messages = []
        with patch("main.run_live") as live:
            code = main.main(["--demo"], input_fn=lambda _: next(commands), output=messages.append)
            live.assert_not_called()
        self.assertEqual(code, 0)
        self.assertTrue(any("COO 보고" in msg for msg in messages))

    def test_manager_tools(self):
        sdk = MagicMock()
        with patch.dict("sys.modules", {"agents": sdk}):
            build_coo("test-model")
        self.assertEqual(sdk.Agent.call_count, 3)
        self.assertEqual(len(sdk.Agent.call_args.kwargs["tools"]), 2)
        self.assertEqual(sdk.Agent.call_args.kwargs["name"], "COO")


commands = iter(["", "사업 검토", "exit"])
if __name__ == "__main__":
    unittest.main()
