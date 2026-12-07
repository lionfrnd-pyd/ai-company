# AI Company OS · v0.1

CEO(사람)가 업무를 지시하면 COO가 전략기획 및 개발 Agent에게 위임하고 결과를 종합하는 초기 MVP입니다.

## Ubuntu / WSL (Python 3.11 이상 권장)

```bash
git clone https://github.com/lionfrnd-pyd/ai-company.git
cd ai-company
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
chmod 600 .env
nano .env
python main.py
```

.env에 개인 OpenAI API 키를 설정하세요. OPENAI_MODEL은 계정에서 사용 가능한 모델로 변경할 수 있습니다. ChatGPT 구독과 API 요금은 별도입니다.

API 호출 없이 데모: `python main.py --demo`  
API 호출 없이 테스트: `python -m unittest discover -s tests -v`

데모와 단위 테스트는 표준 라이브러리만 사용합니다. 실제 AI 실행에는 requirements.txt의 패키지가 필요합니다.

실행 예: "신규 수익형 앱의 사업성 및 기술 구현 계획을 검토해줘."
종료: exit 또는 quit

## 구조
- main.py: CEO CLI, 데모 및 오류 처리
- ai_company/coo.py: COO와 전문 Agent 구성
- prompts/: 직책별 업무 규정
- tests/: 오프라인 단위 테스트

## 범위 및 보안
- v0.1은 자문/계획 전용입니다. 실제 웹 검색, 파일 수정, 배포, 지출, 외부 통신, 장기 기억, 정기 실행은 연결하지 않습니다.
- 각 지시는 독립적으로 실행됩니다. 대화 기억은 유지하지 않습니다.
- COO 및 전문 Agent의 최대 턴을 제한하지만 이는 비용 상한이 아닙니다. API 프로젝트 예산 및 사용량을 별도 관리하세요.
- SDK 추적은 기본 비활성화합니다. 실제 모드에서는 입력이 API 제공자에게 전송됩니다.
- 키, 업무 데이터, 개인 정보, 재직 중인 회사 내부 자료를 저장소나 프롬프트에 올리지 마세요.
- 데모 출력은 고정된 예시이며 실제 AI 실행이 아닙니다.

## 다음 버전
v0.2: SQLite 기반 업무관리, 실행 이력 및 승인 대기 상태.

공식 SDK: https://openai.github.io/openai-agents-python/
