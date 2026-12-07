"""Manager pattern: COO retains control and calls specialist agents as tools."""
from pathlib import Path

PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"


def load_prompt(role: str) -> str:
    if role not in {"coo", "strategy", "developer"}:
        raise ValueError("Unknown role")
    return (PROMPT_DIR / f"{role}.md").read_text(encoding="utf-8")


def build_coo(model: str):
    from agents import Agent

    strategy = Agent(
        name="Strategy Agent",
        model=model,
        instructions=load_prompt("strategy"),
    )
    developer = Agent(
        name="Developer Agent",
        model=model,
        instructions=load_prompt("developer"),
    )
    return Agent(
        name="COO",
        model=model,
        instructions=load_prompt("coo"),
        tools=[
            strategy.as_tool(
                tool_name="strategy_department",
                tool_description="사업성, 수익모델 및 고객 검증 계획을 검토한다.",
                max_turns=3,
            ),
            developer.as_tool(
                tool_name="development_department",
                tool_description="기술 타당성과 개발 및 테스트 계획을 검토한다.",
                max_turns=3,
            ),
        ],
    )


def run_live(command: str, model: str) -> str:
    from agents import Runner, set_tracing_disabled

    set_tracing_disabled(True)
    result = Runner.run_sync(build_coo(model), command, max_turns=8)
    return str(result.final_output)


def run_demo(command: str) -> str:
    return (
        "[데모: 실제 AI 또는 API 호출 없음]\n"
        f"CEO 지시: {command}\n"
        "전략기획팀 (예시): 고객 문제와 유료 수요 검증 계획 수립\n"
        "개발팀 (예시): 기술 타당성 및 MVP 테스트 계획 수립\n"
        "COO (예시): 검증 결과에 따라 개발 여부 결정 요청\n"
        "실제 외부 작업 수행 없음"
    )
