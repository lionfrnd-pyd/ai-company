import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
import main
from ai_company.coo import build_coo,load_prompt,run_demo
from ai_company.store import TaskStore,TaskError
from ai_company.service import execute
from ai_company.research import Evidence


class Tests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)/"test.sqlite3"
        self.store=TaskStore(self.path,"demo")

    def test_prompts(self):
        for role in ("coo","strategy","developer"):
            self.assertTrue(load_prompt(role))
        with self.assertRaises(ValueError):
            load_prompt("../secret")

    def test_demo(self):
        self.assertIn("실제 AI 또는 API 호출 없음",run_demo("시장",True))

    def test_cli_restart(self):
        commands=iter(["/research 시장 조사","/approve 1 승인","exit"])
        messages=[]
        with patch("main.run_live") as live:
            self.assertEqual(main.main(["--demo","--db",str(self.path)],lambda _:next(commands),messages.append),0)
            live.assert_not_called()
        other=TaskStore(self.path,"demo")
        self.assertEqual(other.get(1)["status"],"COMPLETED")
        self.assertEqual(other.get(1)["research"],1)
        self.assertEqual(other.events(1)[-1]["event"],"CEO_APPROVED")
        self.assertIn("실제 검색 및 출처 없음",other.get(1)["report"])

    def test_lifecycle(self):
        i=self.store.create("사업")
        with self.assertRaises(TaskError):
            self.store.decide(i,True)
        execute(self.store,i,lambda c,r:"보고")
        self.assertEqual(self.store.get(i)["status"],"REVIEW")
        self.store.decide(i,True)
        j=self.store.create("후속",parent_id=i)
        self.assertIn("보고",self.store.context(j))
        self.assertEqual(self.store.list(search="보고")[0]["id"],i)
        self.assertEqual(self.store.counts()["COMPLETED"],1)
        self.assertEqual(self.store.list("OPEN")[0]["id"],j)

    def test_fail_retry_reject(self):
        i=self.store.create("사업")
        def broken(c,r):
            raise RuntimeError("secret")
        with self.assertRaises(TaskError):
            execute(self.store,i,broken)
        self.assertNotIn("secret",str(self.store.events(i)))
        self.store.retry(i)
        execute(self.store,i,lambda c,r:"보고")
        self.store.decide(i,False)
        self.assertEqual(self.store.get(i)["status"],"REJECTED")

    def test_mode_isolation(self):
        with self.assertRaises(TaskError):
            TaskStore(self.path,"live")

    def test_manager_tools(self):
        sdk=MagicMock()
        with patch.dict("sys.modules",{"agents":sdk}):
            build_coo("test-model")
        self.assertEqual(sdk.Agent.call_count,3)
        self.assertEqual(sdk.Agent.call_args_list[0].kwargs["tools"],[])
        self.assertEqual(len(sdk.Agent.call_args.kwargs["tools"]),2)

    def test_research_tool(self):
        sdk=MagicMock()
        with patch.dict("sys.modules",{"agents":sdk}):
            build_coo("test-model",research=True)
        sdk.WebSearchTool.assert_called_once()
        self.assertEqual(len(sdk.Agent.call_args_list[0].kwargs["tools"]),1)
        self.assertNotIn("tools",sdk.Agent.call_args_list[1].kwargs)

    def test_api_sources(self):
        e=Evidence()
        citation={"type":"url_citation","url":"https://example.com/a","title":"Example"}
        e.collect([{"output":[{"type":"web_search_call","status":"completed"},
                 {"type":"message","content":[{"annotations":[citation,citation,
                  {"type":"url_citation","url":"javascript:bad"},
                  {"type":"url_citation","url":"https://user:secret@example.com"}]}]}]}])
        self.assertEqual(e.calls,1)
        self.assertEqual(len(e.sources),1)
        self.assertIn("https://example.com/a",e.render())
        self.assertNotIn("secret",e.render())

    def test_no_sources(self):
        self.assertIn("출처가 부족",Evidence().render())
