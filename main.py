"""CEO command-line interface."""
import argparse
import os
import sys
from pathlib import Path
from ai_company.coo import run_demo, run_live


def main(argv=None, input_fn=input, output=print):
    parser = argparse.ArgumentParser(description="AI Company OS v0.1")
    parser.add_argument("--demo", action="store_true", help="API 호출 없는 고정 예시")
    args = parser.parse_args(argv)
    if not args.demo:
        try:
            from dotenv import load_dotenv
            load_dotenv(Path(__file__).resolve().parent / ".env")
            if not os.getenv("OPENAI_API_KEY", "").strip():
                output("OPENAI_API_KEY를 .env에 설정하세요.")
                return 2
        except ImportError:
            output("pip install -r requirements.txt 를 실행하세요.")
            return 2

    output("AI Company OS v0.1 | CEO Console")
    while True:
        try:
            command = input_fn("CEO > ").strip()
        except (EOFError, KeyboardInterrupt):
            output("종료")
            return 0
        if command.lower() in {"exit", "quit"}:
            return 0
        if not command:
            continue
        try:
            report = run_demo(command) if args.demo else run_live(
                command, os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
            )
            output("\n[COO 보고]\n" + report)
        except Exception as exc:
            # Avoid printing raw provider errors that may include sensitive data.
            output(f"실행 실패: {type(exc).__name__}. API 설정과 사용량을 확인하세요.")


if __name__ == "__main__":
    sys.exit(main())
