import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from ai_company.store import TaskStore,TaskError
from ai_company.development import Development,snapshot,apply_changes,config
import json


class DevelopmentTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.config=self.root/"config.json"
        self.repo="example/project"
        self.config.write_text(json.dumps({"repositories":{self.repo:{"base":"main","image":"dev:local","test":["python3","-V"]}}}))
        self.store=TaskStore(self.root/"db.sqlite3")
        self.dev=Development(self.store,self.root/"jobs",self.config)

    def test_allowlist(self):
        self.assertEqual(config(self.config,self.repo)["base"],"main")
        for repo in ("other/project","../project","https://github.com/example/project"):
            with self.assertRaises(TaskError):
                config(self.config,repo)

    def test_demo_block(self):
        demo=Development(self.store,self.root/"jobs",self.config,"demo")
        with self.assertRaises(TaskError):
            demo.start(self.repo,"test")

    def fake_develop(self,i,cfg):
        self.dev.change(i,"RUNNING","REVIEW","tests passed",sha="a"*40,summary="test")

    def test_approval_gate(self):
        with patch.object(self.dev,"_develop",side_effect=self.fake_develop):
            i=self.dev.start(self.repo,"test")
        with patch("ai_company.development.git") as git:
            with self.assertRaises(TaskError):
                self.dev.publish(i)
            git.assert_not_called()
        with self.assertRaises(TaskError):
            self.dev.decide(i,True,"b"*40)
        self.dev.decide(i,True,"a"*40)
        self.assertEqual(self.dev.get(i)["status"],"APPROVED")
        self.assertEqual(self.dev.events(i)[-1]["event"],"APPROVED")

    def test_failed_and_rejected(self):
        with patch.object(self.dev,"_develop",side_effect=TaskError("test failed")):
            with self.assertRaises(TaskError):
                self.dev.start(self.repo,"test")
        self.assertEqual(self.dev.get(1)["status"],"FAILED")
        with patch.object(self.dev,"_develop",side_effect=self.fake_develop):
            i=self.dev.start(self.repo,"again")
        self.dev.decide(i,False)
        self.assertEqual(self.dev.get(i)["status"],"REJECTED")

    def test_publish_verified_sha_only(self):
        with patch.object(self.dev,"_develop",side_effect=self.fake_develop):
            i=self.dev.start(self.repo,"test")
        self.dev.decide(i,True,"a"*40)
        remote="https://github.com/example/project.git"
        with patch("ai_company.development.git",side_effect=["a"*40,remote,""]) as git, patch("ai_company.development.command",return_value="https://github.com/example/project/pull/1") as cmd:
            url=self.dev.publish(i)
            self.assertIn(("push",remote,"a"*40+":refs/heads/"+self.dev.get(i)["branch"]),[x.args[1:] for x in git.call_args_list])
            self.assertIn("create",cmd.call_args.args[0])
        self.assertEqual(url,"https://github.com/example/project/pull/1")
        self.assertEqual(self.dev.get(i)["status"],"PUBLISHED")

    def test_changed_sha_refused(self):
        with patch.object(self.dev,"_develop",side_effect=self.fake_develop):
            i=self.dev.start(self.repo,"test")
        self.dev.decide(i,True,"a"*40)
        with patch("ai_company.development.git",return_value="b"*40) as git:
            with self.assertRaises(TaskError):
                self.dev.publish(i)
            self.assertEqual(git.call_count,1)
        self.assertEqual(self.dev.get(i)["status"],"APPROVED")

    def test_snapshot_and_protected(self):
        a,b=self.root/"a",self.root/"b"
        a.mkdir(); b.mkdir()
        (a/"file.py").write_text("before")
        (b/"file.py").write_text("after")
        self.assertEqual(apply_changes(a,b,snapshot(a),snapshot(b)),["file.py"])
        self.assertEqual((a/"file.py").read_text(),"after")
        (b/".env").write_text("not allowed")
        with self.assertRaises(TaskError):
            apply_changes(a,b,snapshot(a),snapshot(b))
        self.assertFalse((a/".env").exists())
        (b/"link").symlink_to(a/"file.py")
        with self.assertRaises(TaskError):
            snapshot(b)
