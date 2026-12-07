"""CEO console."""
import argparse
import os
import sqlite3
import sys
from pathlib import Path
from ai_company import __version__
from ai_company.coo import run_demo, run_live
from ai_company.service import execute
from ai_company.store import TaskStore, TaskError

ROOT=Path(__file__).resolve().parent
HELP="""일반 문장: 업무 등록 및 실행 (검색 없음)
/research 내용: 공개 웹 조사 등록 및 실행
/new 내용: 대기 업무 등록
/newresearch 내용: 조사 업무 대기 등록
/run ID: 대기 업무 실행
/list [open|all|상태]: 목록
/show ID: 지시 및 보고서
/events ID: 실행 및 결재 이력
/search 검색어: 로컬 과거 업무 검색
/approve ID [메모]: 보고서 승인
/reject ID [사유]: 반려
/followup ID 내용: 승인 완료 업무 참조 등록 (검색 없음)
/retry ID: 실패 업무 재등록
/recover ID CONFIRM: 중단된 업무 실패 처리 (실행 중 아님을 확인)
/summary: 상태별 건수
/help: 도움말
exit: 종료"""


def live_runner(command,research=False):
    from dotenv import load_dotenv
    load_dotenv(ROOT/".env")
    if not os.getenv("OPENAI_API_KEY","").strip():
        raise RuntimeError("Missing API key")
    return run_live(command,os.getenv("OPENAI_MODEL","gpt-4.1-mini"),research,
                    os.getenv("OPENAI_RESEARCH_MODEL") or None)


def run_task(store,i,runner,output):
    output(f"업무 #{i} 실행")
    output("[COO 보고]\n"+execute(store,i,runner))
    output(f"CEO 승인 대기: /approve {i} 또는 /reject {i}")


def handle(command,store,runner,output):
    if not command.startswith("/"):
        run_task(store,store.create(command),runner,output)
        return
    action,_,rest=command.partition(" ")
    action=action.lower()
    rest=rest.strip()
    if action=="/help":
        output(HELP)
    elif action in ("/new","/newresearch","/research"):
        i=store.create(rest,research=action!="/new")
        if action=="/research":
            run_task(store,i,runner,output)
        else:
            output(f"업무 #{i} 등록 완료")
    elif action=="/summary":
        output(" | ".join(f"{k}: {v}" for k,v in store.counts().items()))
    elif action in ("/list","/search"):
        if action=="/search" and not rest:
            raise TaskError("검색어를 입력하세요.")
        rows=store.list(status=rest.upper() if action=="/list" else None,
                        search=rest if action=="/search" else None)
        for t in rows:
            output(f"#{t['id']} [{t['status']}] {'[조사] ' if t['research'] else ''}{t['command'][:100]}")
        if not rows:
            output("조회된 업무 없음")
    elif action in ("/show","/events","/run","/approve","/reject","/followup","/retry","/recover"):
        raw,_,note=rest.partition(" ")
        try:
            i=int(raw)
            if i<1:
                raise ValueError
        except ValueError:
            raise TaskError("양의 정수 업무 ID를 입력하세요.") from None
        if action=="/show":
            t=store.get(i)
            output(f"#{i} [{t['status']}] {t['command']} | UTC {t['updated_at']}")
            output(t["report"] or t["error"] or "보고서 없음")
        elif action=="/events":
            for e in store.events(i):
                output(f"{e['created_at']} UTC {e['event']} {e['detail']}")
        elif action=="/run":
            run_task(store,i,runner,output)
        elif action in ("/approve","/reject"):
            store.decide(i,action=="/approve",note)
            output(f"업무 #{i}: {store.get(i)['status']}")
        elif action=="/followup":
            output(f"후속 업무 #{store.create(note,parent_id=i)} 등록 완료")
        elif action=="/retry":
            store.retry(i)
            output(f"재등록 완료: /run {i}")
        else:
            if note!="CONFIRM":
                raise TaskError(f"다른 실행이 없는지 확인 후 /recover {i} CONFIRM")
            store.fail(i,"Manual recovery")
            output(f"실패 처리 완료: /retry {i}")
    else:
        raise TaskError("알 수 없는 명령. /help 참고")


def main(argv=None,input_fn=input,output=print):
    p=argparse.ArgumentParser(description=f"AI Company OS v{__version__}")
    p.add_argument("--demo",action="store_true")
    p.add_argument("--db",type=Path)
    args=p.parse_args(argv)
    mode="demo" if args.demo else "live"
    try:
        store=TaskStore(args.db or ROOT/"data"/f"{mode}.sqlite3",mode)
    except (TaskError,OSError,sqlite3.Error) as exc:
        output(f"DB 초기화 실패: {type(exc).__name__}")
        return 2
    runner=run_demo if args.demo else live_runner
    output(f"AI Company OS v{__version__} | {mode.upper()} | /help")
    while True:
        try:
            command=input_fn("CEO > ").strip()
            if command.lower() in ("exit","quit"):
                return 0
            if command:
                handle(command,store,runner,output)
        except (EOFError,KeyboardInterrupt):
            output("종료")
            return 0
        except TaskError as exc:
            output(str(exc))
        except Exception as exc:
            output(f"실행 실패: {type(exc).__name__}. 설정과 DB를 확인하세요.")


if __name__=="__main__":
    sys.exit(main())
