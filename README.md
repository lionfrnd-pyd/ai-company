# AI Company OS · v0.3.0

CEO → COO → 전략기획/개발 Agent. V0.2 SQLite 업무관리와 V0.3 공개 웹 조사 통합.

## 실행 (Ubuntu/WSL, Python 3.11+)
기존 사용자:
```bash
cd ai-company
git pull --ff-only
source .venv/bin/activate
pip install -r requirements.txt
python main.py --demo
```
신규 사용자:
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
개인 OPENAI_API_KEY 설정. OPENAI_MODEL 및 선택적 OPENAI_RESEARCH_MODEL은 계정에서 사용 가능한 Responses API 웹 검색 지원 모델로 설정. ChatGPT 구독과 API는 별도 요금. 데모는 실제 검색/AI 호출 없음.

## CEO 콘솔
| 명령 | 역할 |
|---|---|
| 일반 문장 | 등록 후 실행 (검색 없음) |
| /research 최근 해외 수익형 앱 5개 조사 | 공개 웹 조사 실행 |
| /new 내용 | 일반 업무 대기 등록 |
| /newresearch 내용 | 조사 업무 대기 등록 |
| /run 1 | 대기 업무 실행 |
| /list open | 미완료 업무 |
| /list all | 전체 목록 (최근 50건) |
| /show 1 | 보고서 및 출처 |
| /events 1 | 실행 및 결재 이력 |
| /search 키워드 | 로컬 DB 검색 |
| /approve 1 메모 | 보고서 승인 |
| /reject 1 사유 | 반려 |
| /followup 1 내용 | 승인된 과거 보고서 참조 등록 |
| /retry 1 | 실패 업무 재등록 |
| /recover 1 CONFIRM | 중단 업무 복구 (다른 실행이 없을 때만) |
| /summary | 상태별 건수 |
| /help | 도움말 |

PENDING → RUNNING → REVIEW → COMPLETED/REJECTED, 실패 시 FAILED. 자동 재시도 없음.
DB: data/live.sqlite3 또는 data/demo.sqlite3. --db 경로 지정 가능. 모드 혼용 금지.
DB는 평문이며 Git에서 제외. 단일 운영자 CLI. 모든 시간 UTC. 백업은 종료 후 수행.

## 조사
/research 또는 /newresearch로 공개 검색을 명시적으로 허용한다. 전략기획 Agent만 WebSearchTool 사용. API가 반환한 URL 인용 메타데이터와 완료 검색 호출 수를 프로그램이 수집하여 보고서 끝에 첨부한다. 검색 호출을 확인하지 못하면 실패 처리한다. 인용 URL이 없으면 명시한다. 인용의 정확한 주장 뒷받침 여부는 CEO가 검토해야 한다. 검색에 민감 정보를 넣지 않는다. /search는 인터넷이 아닌 DB 검색이다.

## 제한
실제 소스 수정, 배포, 지출, 고객 연락, 스케줄러, 비용 집계는 아직 지원하지 않는다. 승인 대상은 보고서 수락뿐. 과거 업무는 /followup으로 선택한 승인된 자료만 모델에 전달한다. API 호출 비용 제한은 계정에서 별도 관리한다. 모델 턴 제한은 금액 상한이 아니다. 실제 업무 및 선택한 자료가 API에 전송되므로 재직 회사 자료나 개인정보를 입력하지 않는다. SDK tracing 비활성화.

## 테스트
```bash
python -m unittest discover -s tests -v
```
CI는 실제 키 없이 단위 테스트와 SDK 구성 검사. 유료 실검색은 별도 수동 테스트.
공식 SDK: https://openai.github.io/openai-agents-python/
