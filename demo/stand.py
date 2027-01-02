"""Private Bazaltix demo on a dedicated Linux Docker host (Python 3.10+)."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess as sp
import sys
import tempfile
import time
from urllib.request import build_opener, ProxyHandler, Request, HTTPRedirectHandler

HERE = Path(__file__).resolve().parent
APPS = json.loads((HERE / "versions.json").read_text())
ROOT = Path.home() / "bazaltix-demo"
GIB = 1024**3
CMS = ["docker", "compose", "-f", str(HERE / "cms.yaml")]
OWNER = "owner@example.org"


class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(app, path, body=None, token=None):
    url = f"http://127.0.0.1:{APPS[app]['port']}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = Request(url, None if body is None else json.dumps(body).encode(), headers)
    with build_opener(ProxyHandler({}), LocalOnly()).open(req, timeout=6) as response:
        raw = response.read(1024 * 1024)
        return raw.decode() if app == "CMS" else json.loads(raw)


def run(*args, cwd=None, stdin=None, quiet=False):
    result = sp.run(args, cwd=cwd, input=stdin, text=True, check=True,
                    stdout=sp.PIPE if quiet else None,
                    umask=0o022 if args[0] in ("git","tar") else 0o077)
    return result.stdout.strip() if quiet else None


def folder(name):
    return ROOT / ("Bazaltix-" + name)


def check():
    if sys.version_info < (3, 10) or sys.platform != "linux":
        raise RuntimeError("Нужны Linux и Python 3.10+")
    for cmd in ("docker", "git", "openssl", "gpg", "tar"):
        if not shutil.which(cmd):
            raise RuntimeError("Нет программы " + cmd)
    run("docker", "compose", "version")
    run(*CMS, "config", "--quiet")
    if sp.run(["docker","buildx","version"],stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode:
        print("Buildx не найден. Проверьте поддержку сборки в установленном Compose.")
    engine = run("docker", "info", "--format", "{{json .}}", quiet=True)
    info = json.loads(engine)
    host = run("docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}", quiet=True)
    if not os.getenv("DOCKER_HOST", host).startswith("unix://") or info["OSType"] != "linux":
        raise RuntimeError("Нужен локальный Docker Engine для Linux")
    disk = Path(info["DockerRootDir"])
    free = shutil.disk_usage(disk if os.access(disk, os.R_OK) else Path("/")).free / GIB
    print(f"Docker · CPU {info['NCPU']} · RAM {info['MemTotal']/GIB:.1f} ГиБ · свободно около {free:.1f} ГиБ")
    if free < 12:
        raise RuntimeError("Для этой сборки заложен запас от 12 ГиБ. Автоочистки нет.")
    if info["MemTotal"] < 3.5 * GIB:
        print("Проверьте доступную память и swap перед сборкой CRM.")
    if not (ROOT / ".stand").exists():
        for spec in APPS.values():
            with socket.socket() as test:
                test.bind(("127.0.0.1", spec["port"]))
        for cmd in (["ps", "-a"], ["volume", "ls"], ["network", "ls"]):
            existing = run("docker", *cmd, "--format", "{{.Names}}" if cmd[0]=="ps" else "{{.Name}}", quiet=True)
            if any(line.lower().startswith("bazaltix-") for line in existing.splitlines()):
                raise RuntimeError("Есть ресурсы Bazaltix. Используйте отдельный хост.")
        if (Path.home()/".config/systemd/user/bazaltix-hub-agent.service").exists():
            raise RuntimeError("У пользователя уже есть служба Hub.")
    print("Предварительная проверка пройдена.")


def checkout(name):
    path = folder(name)
    url = "https://github.com/pvtarget-glitch/" + path.name + ".git"
    commit = APPS[name]["commit"]
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            clone = Path(temp)/"repo"
            run("git", "clone", "--no-checkout", "--single-branch", "--branch", "main", url, str(clone))
            run("git", "checkout", "-B", "main", commit, cwd=clone)
            clone.rename(path)
    if path.is_symlink() or not (path/".git").is_dir():
        raise RuntimeError(f"Проверьте {path}")
    def git(*args):
        return run("git", *args, cwd=path, quiet=True)
    if (git("rev-parse","HEAD") != commit or git("remote","get-url","origin") != url or
            git("branch","--show-current") != "main" or git("status","--porcelain")):
        raise RuntimeError(f"{name} отличается от зафиксированной версии. Файлы сохранены.")
    return path


def private(path, text):
    with path.open("x") as stream:
        stream.write(text)
    path.chmod(0o600)


def credential(name):
    key = ROOT / ("."+name+".password")
    if not key.exists():
        private(key, secrets.token_hex(20))
    return key.read_text().strip()


def seed_crm():
    setup=request("CRM","/api/auth/setup")
    if not setup["firstRun"]:
        if setup["registrationOpen"]:
            raise RuntimeError("Регистрация CRM открыта. Проверьте ALLOW_REGISTRATION.")
        return
    owner = request("CRM","/api/auth/register",dict(
        email=OWNER, password=credential("CRM"), name="Демо", organization="Мастерская", language="ru",
        service=dict(name="Диагностика",durationMinutes=30,price=750)))
    for title, client in [("Ремонт стиральной машины","Клиент А"),("Проверка насоса","Клиент Б")]:
        request("CRM","/api/team/orders",dict(title=title,name=client,assigneeId=owner["master"]["id"]),owner["accessToken"])
    if request("CRM","/api/auth/setup")["registrationOpen"]:
        raise RuntimeError("Регистрация CRM осталась открытой")


def cms(path):
    # Build only tracked files. The working directory and private files stay outside the image.
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        archive = Path(tmp)/"source.tar"
        context = Path(tmp)/"context"
        context.mkdir()
        run("git","archive","-o",str(archive),"HEAD",cwd=path)
        run("tar","-xf",str(archive),"-C",str(context))
        run("docker","build","-f",str(HERE/"cms.Dockerfile"),"-t","bazaltix-demo-cms:"+APPS["CMS"]["version"],str(context))
    if not (ROOT/".cms-installed").exists():
        probe = 'require "core.php";echo readSite()["auth"]?"yes":"no";'
        installed = run(*CMS,"run","--rm","-T","cms","php","-r",probe,quiet=True)
        if installed == "no":
            run(*CMS,"run","--rm","-T","cms","php","setup.php",stdin=credential("CMS")+"\n",quiet=True)
        elif installed != "yes":
            raise RuntimeError("Не удалось определить состояние CMS")
        private(ROOT/".cms-installed","ok")
    run(*CMS,"up","-d")


def healthy(name):
    if name=="CMS":
        return "Bazaltix CMS" in request(name,"/admin")
    result=request(name,"/api/health")
    if result.get("status")!="ok" or result.get("version")!=APPS[name]["version"]:
        return False
    if name=="CRM":
        return result.get("db")=="ok"
    manifest=request(name,"/.well-known/bazaltix.json")
    return manifest.get("id")==name.lower() and manifest.get("version")==result["version"]


def wait(name, seconds):
    end=time.monotonic()+seconds
    while True:
        try:
            if healthy(name):
                return True
        except (OSError,ValueError,AttributeError):
            pass
        if time.monotonic()>=end:
            return False
        time.sleep(2)


def install(name):
    print("Сборка",name,flush=True)
    path=checkout(name)
    if name=="CRM":
        for service in ("api","web"):
            run("docker","compose","build",service,cwd=path)
        run("docker","compose","up","-d","--no-build",cwd=path)
    elif name=="CMS":
        cms(path)
    else:
        if name in ("Hub","Monitor") and not (path/".env").exists():
            text=(path/".env.example").read_text().replace("ADMIN_PASSWORD=\n","ADMIN_PASSWORD="+secrets.token_hex(20)+"\n")
            private(path/".env",text.replace("CMS_URL=\n","CMS_URL=http://127.0.0.1:8180\n"))
        run("./setup.sh",cwd=path,quiet=True)
    if not wait(name,180):
        raise RuntimeError(f"{name} не подтвердил готовность. Проверьте Docker Compose и журналы.")
    if name=="CRM":
        seed_crm()


def status():
    failed=[]
    for name,spec in APPS.items():
        ok=wait(name,0)
        print(name, spec["port"], "OK" if ok else "проверьте запуск или версию")
        if not ok:
            failed.append(name)
    ids=run("docker","ps","--filter","name=bazaltix-","-q",quiet=True).split()
    if ids:
        run("docker","stats","--no-stream","--format","{{.Name}} {{.CPUPerc}} {{.MemUsage}}",*ids)
    run("docker","system","df")
    if failed:
        raise RuntimeError("Не прошли проверку: "+", ".join(failed))


def credentials():
    if not sys.stdout.isatty():
        raise RuntimeError("Показывайте начальные пароли только в личном терминале.")
    for name in APPS:
        if name in ("CRM","CMS"):
            value=(ROOT/("."+name+".password")).read_text().strip()
        else:
            value=next(line.split("=",1)[1] for line in (folder(name)/".env").read_text().splitlines()
                       if line.startswith("ADMIN_PASSWORD="))
        print(name, {"CRM":OWNER,"CMS":"owner"}.get(name,"admin"),value)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("check","up","status","credentials","agent"))
    action=parser.parse_args().action
    os.umask(0o077)
    for var in list(os.environ):
        if var.startswith("COMPOSE_") or var.endswith("_PORT") or var in ("ALLOW_REGISTRATION","COOKIE_SECURE"):
            os.environ.pop(var)
    os.environ.update(COMPOSE_PARALLEL_LIMIT="1",GIT_TERMINAL_PROMPT="0")
    if action=="credentials":
        return credentials()
    if action=="agent":
        return run(sys.executable,"bridge.py",cwd=folder("Hub"))
    if action=="status":
        return status()
    check()
    if action=="check":
        return
    ROOT.mkdir(mode=0o700,exist_ok=True)
    if ROOT.is_symlink() or ROOT.stat().st_uid!=os.getuid() or ROOT.stat().st_mode & 0o077:
        raise RuntimeError("Проверьте владельца и права каталога стенда")
    marker=ROOT/".stand"
    if not marker.exists():
        if any(ROOT.iterdir()):
            raise RuntimeError("Каталог стенда уже занят")
        private(marker,"Bazaltix demo v1")
    if marker.read_text()!="Bazaltix demo v1":
        raise RuntimeError("Неизвестный каталог")
    with marker.open() as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for name in [n for n in APPS if n!="Hub"]+["Hub"]:
            install(name)
        if not os.getenv("CI") and shutil.which("systemctl") and sp.run(["systemctl","--user","show-environment"],stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode==0:
            run(sys.executable,"service.py","install",cwd=folder("Hub"))
        else:
            print("Нет пользовательского systemd. Для управления запустите stand.py agent в отдельном терминале.")
        status()


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,RuntimeError,sp.CalledProcessError) as error:
        sys.exit(str(error))
