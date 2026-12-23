"""Inspect one queue. No external services or actual assignments."""
import argparse

from board import visible
from cases import CASES


def dispatch_text(rows, select):
    chosen = select(rows)
    if chosen is None:
        return "暂无可派任务"
    return "下一张工单 " + chosen.id


def main():
    parser = argparse.ArgumentParser(description="查看一个合成派单场景")
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--version", choices=("before", "after"), default="after")
    args = parser.parse_args()
    if args.version == "before":
        from before.dispatch import next_task
    else:
        from dispatch import next_task

    rows = list(CASES[args.case])
    print(args.version, args.case, flush=True)
    for task in rows:
        state = "已归档" if task.archived else "可派"
        print(task.id, task.created, "优先级", task.priority, state)
    board = visible(rows)
    print("看板顺序", " ".join(t.id for t in board) or "空", flush=True)
    print(dispatch_text(rows, next_task))


if __name__ == "__main__":
    main()
