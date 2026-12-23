"""Run the three-stage experiment offline and retain one fresh evidence directory."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
FILES = ("board.py", "before/__init__.py", "before/dispatch.py", "dispatch.py",
         "cases.py", "demo.py", "test_dispatch.py", "test_usage.py", "check.py", "reproduce.py")
STAGES = (
    ("01-original", "before", "original", 0),
    ("02-boundaries", "before", "extended", 1),
    ("03-fixed", "after", "extended", 0),
)
# Verify the identity and observed values of each check, not just the pass count.
CONTRACT = (
    ("oldest", ["T01", "T02"], "T01"),
    ("priority", ["T01", "T02"], "T02"),
    ("archive", ["T00", "T01"], "T01"),
    ("all_archived", ["T00"], None),
    ("empty", [], None),
)


def save(path, text):
    path.write_bytes(text.encode("utf-8"))


def source_hashes():
    return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in FILES}


def execute(folder, name, *args):
    # Ignore local bytecode and use UTF-8 even on Windows consoles.
    # -B prevents writing .pyc files but still reads stale bytecode.
    cache = folder.relative_to(ROOT).as_posix() + "/.pycache"
    flags = ["-E", "-B", "-S", "-X", "utf8", "-X", "pycache_prefix=" + cache]
    command = " ".join(["python", *flags, *args])
    proc = subprocess.run([sys.executable, *flags, *args], cwd=ROOT,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding="utf-8", errors="replace")
    output = proc.stdout.replace(str(ROOT), ".").replace(ROOT.as_posix(), ".")
    log = name + ".log"
    save(folder / log, "$ " + command + "\n" + output + "\nexit=" + str(proc.returncode) + "\n")
    return {"command": command, "exit": proc.returncode, "log": log}, output


def stage(folder, name, version, suite, wanted_exit):
    record, text = execute(folder, name, "check.py", version, suite)
    rows = [json.loads(line[7:]) for line in text.splitlines() if line.startswith("RESULT ")]
    spec = CONTRACT[:3] if suite == "original" else CONTRACT
    module = "before.dispatch" if version == "before" else "dispatch"
    ok = (record["exit"] == wanted_exit and len(rows) == len(spec)
          and "selector=" + module + ".next_task" in text)
    for row, (case, inputs, expected) in zip(rows, spec):
        ok &= (row["case"], row["inputs"], row["expected"]) == (case, inputs, expected)
        if version == "before" and case in ("all_archived", "empty"):
            ok &= (row["status"] == "ERROR" and row["actual"] == "ValueError"
                   and "empty" in row["message"] and "min(" in row["message"])
        else:
            ok &= row["status"] == "PASS" and row["actual"] == expected
    if wanted_exit == 1:
        ok &= text.count("ValueError: min(") == 2 and "FAILED (errors=2)" in text
    record.update(name=name, version=version, suite=suite, expected_exit=wanted_exit,
                  reproduced=ok, results=rows)
    print(name, "pass={}/{}".format(sum(r["status"] == "PASS" for r in rows), len(rows)),
          "errors=" + str(sum(r["status"] == "ERROR" for r in rows)),
          "exit=" + str(record["exit"]), "reproduced=" + str(ok))
    return record


def markdown(rec):
    result = "复现符合预期" if rec["ok"] else "复现异常，请检查日志"
    lines = [
        "# 派单实验验收记录", "",
        f'**{result}**　{rec["time_utc"]} · {rec["os"]} · Python {rec["python"]}', "",
        "本地合成任务。修复前和修复后使用同一组五项断言。第二阶段预期出现两个异常，"
        "仅在异常类型、用例、输出和退出码均符合预期时，才能确认复现成功。", "",
        "阶段 | 版本 | 测试通过 | 报错 | 预期退出码 | 实际退出码 | 复现核对",
        "---|---|---:|---:|---:|---:|---",
    ]
    for s in rec["stages"]:
        n = sum(r["status"] == "PASS" for r in s["results"])
        errors = sum(r["status"] == "ERROR" for r in s["results"])
        lines.append(f'[{s["name"]}]({s["log"]}) | {s["version"]} | {n}/{len(s["results"])} '
                     f'| {errors} | {s["expected_exit"]} | {s["exit"]} | '
                     + ("符合" if s["reproduced"] else "不符"))
    for s in rec["stages"]:
        lines += ["", f'## {s["name"]}', "", "`" + s["command"] + "`", "",
                  "检查 | 输入 | 预期 | 实测 | 结果", "---|---|---|---|---"]
        for r in s["results"]:
            lines.append(f'{r["case"]} | [{", ".join(r["inputs"])}] | {r["expected"]} '
                         f'| {r["actual"]} | {r["status"]}')
            if r.get("message"):
                lines[-1] += " · " + " ".join(r["message"].splitlines()).replace("|", "\\|")
    extra = rec["additional"]
    lines += ["", "## 调用方与补充检查", "",
              f'[运行日志]({extra["log"]}) · 退出码 {extra["exit"]} · '
              + ("六项通过" if extra["reproduced"] else "需核对") + "。不计入上面的五项。", "",
              "## 本次运行的文件版本", "",
              "文件 | SHA-256", "---|---"]
    lines.extend(f"`{key}` | `{value}`" for key, value in rec["sha256"].items())
    lines += ["", "[机器可读记录](receipt.json) · 仅验收离线选取与展示逻辑，未覆盖并发或真实发单。", ""]
    return "\n".join(lines)


def main():
    now = datetime.now(timezone.utc)
    folder = ROOT / "runs" / now.strftime("%Y%m%dT%H%M%S-%fZ")
    folder.mkdir(parents=True)
    print("evidence:", folder.relative_to(ROOT).as_posix())
    hashes = source_hashes()
    steps = [stage(folder, *spec) for spec in STAGES]
    extra, text = execute(folder, "04-usage", "-m", "unittest", "-v", "test_usage")
    extra["reproduced"] = (extra["exit"] == 0 and "Ran 6 tests" in text
                           and text.rstrip().endswith("OK") and text.count(" ... ok") == 6)
    print("04-usage", "exit=" + str(extra["exit"]), "reproduced=" + str(extra["reproduced"]))
    ok = all(s["reproduced"] for s in steps) and extra["reproduced"] and hashes == source_hashes()
    receipt = dict(time_utc=now.isoformat(), python=platform.python_version(), os=platform.system(),
                   stages=steps, additional=extra, sha256=hashes, ok=ok)
    save(folder / "receipt.json", json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    save(folder / "acceptance.md", markdown(receipt))
    print("REPLAY OK" if ok else "REPLAY MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
