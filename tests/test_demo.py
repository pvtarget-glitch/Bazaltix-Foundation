import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from demo import stand


class DemoTests(unittest.TestCase):
    def setUp(self):
        path=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(stand,"ROOT",path))

    def test_inventory(self):
        ports=set()
        catalog=(stand.HERE.parent/"CATALOG.md").read_text()
        self.assertEqual(len(stand.APPS),11)
        for app,data in stand.APPS.items():
            self.assertRegex(data["commit"],r"^[a-f0-9]{40}$")
            self.assertNotIn(data["port"],ports)
            ports.add(data["port"])
            row=next(line for line in catalog.splitlines() if f"[{app}](" in line and line.startswith("|"))
            self.assertIn(data["version"],row)
        self.assertEqual(ports,set(range(8080,8181,10)))

    def test_private_secret_persists(self):
        secret=stand.credential("CMS")
        self.assertEqual(stand.credential("CMS"),secret)
        self.assertNotEqual(stand.credential("CRM"),secret)
        self.assertEqual((stand.ROOT/".CMS.password").stat().st_mode & 0o777,0o600)

    @patch.object(stand,"request")
    def test_seed_only_once(self,request):
        request.return_value={"firstRun":False,"registrationOpen":False}
        stand.seed_crm()
        request.assert_called_once_with("CRM","/api/auth/setup")
        self.assertFalse(list(stand.ROOT.iterdir()))

    @patch.object(stand,"request")
    def test_health(self,request):
        def probe(name,path):
            version=stand.APPS[name]["version"]
            if name=="CMS":
                return "Bazaltix CMS"
            if path=="/api/health":
                return dict(status="ok",version=version,db="ok")
            return dict(version=version,id=name.lower())
        request.side_effect=probe
        for name in stand.APPS:
            self.assertTrue(stand.healthy(name))
        request.side_effect=None
        request.return_value=dict(status="ok",version="0.0.0")
        self.assertFalse(stand.healthy("Hub"))

    def test_checkout_under_private_umask(self):
        repo=stand.ROOT/"repo"
        repo.mkdir()
        stand.run("git","init","-q","-b","main",cwd=repo)
        (repo/"main.py").write_text("print('demo')")
        stand.run("git","add","main.py",cwd=repo)
        stand.run("git","-c","user.name=Demo","-c","user.email=demo@example.org","commit","-qm","fixture",cwd=repo)
        commit=stand.run("git","rev-parse","HEAD",cwd=repo,quiet=True)
        config={"GIT_CONFIG_COUNT":"1","GIT_CONFIG_KEY_0":"url."+repo.as_uri()+".insteadOf",
                "GIT_CONFIG_VALUE_0":"https://github.com/pvtarget-glitch/Bazaltix-Forms.git"}
        original=stand.run
        def local(*args,**kwargs):
            if args[1:4]==("remote","get-url","origin"):
                return original("git","config","remote.origin.url",**kwargs)
            return original(*args,**kwargs)
        mask=os.umask(0o077)
        try:
            with patch.dict(os.environ,config),patch.dict(stand.APPS["Forms"],commit=commit),patch.object(stand,"run",local):
                path=stand.checkout("Forms")
                self.assertTrue((path/"main.py").stat().st_mode & 0o004)
                (path/"main.py").write_text("changed")
                with self.assertRaises(RuntimeError):
                    stand.checkout("Forms")
                self.assertEqual((path/"main.py").read_text(),"changed")
        finally:
            os.umask(mask)
