# AI Company OS · v0.4.0

CEO → COO → 전략기획/개발 Agent. V0.2 업무관리, V0.3 웹 조사, V0.4 격리 개발 및 PR 등록.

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
자동 병합, 배포, 지출, 고객 연락, 스케줄러, 비용 집계는 아직 지원하지 않는다. 일반 업무 승인과 개발 커밋 승인은 분리한다. 과거 업무는 /followup으로 선택한 승인된 자료만 모델에 전달한다. API 호출 비용 제한은 계정에서 별도 관리한다. 모델 턴 제한은 금액 상한이 아니다. 실제 업무 및 선택한 자료가 API에 전송되므로 재직 회사 자료나 개인정보를 입력하지 않는다. SDK tracing 비활성화.

## 테스트
```bash
python -m unittest discover -s tests -v
```
CI는 실제 키 없이 단위 테스트와 SDK 구성 검사. 유료 실검색은 별도 수동 테스트.
공식 SDK: https://openai.github.io/openai-agents-python/

## V0.4 개발 Agent
기존 COO/전략기획 업무는 그대로 유지. 실제 개발은 CEO가 /dev로 별도 명시적으로 실행한다. 모델이 직접 개발 도구를 호출하지는 않는다.
필수: Linux/WSL, Git, Docker, GitHub CLI(gh), 개인 OpenAI API 키. Docker가 실제로 작동하는지 확인하고 신뢰하는 개인 저장소만 허용한다.

```bash
# 사용자가 검토한 OpenCode v2 패키지 버전 지정 (예: npm view @opencode/cli versions)
export OPENCODE_VERSION='검토한_정확한_버전'
docker build --build-arg OPENCODE_VERSION="$OPENCODE_VERSION" -t ai-company-developer:local -f docker/developer.Dockerfile .
cp config/development.example.json config/development.json
nano config/development.json
gh auth login
gh auth setup-git
nano .env
python main.py
```

.env에 별도 저한도 개인 AI_COMPANY_DEV_API_KEY와 AI_COMPANY_DEV_MODEL=openai/gpt-4.1-mini 설정. 개발 모델/CLI 호환성은 설치 후 확인한다.
development.json의 repositories에 허용 대상, 기준 브랜치, 로컬 Docker 이미지, 테스트 인자 배열을 설정한다. 예시는 ai-company의 표준 라이브러리 테스트용. Android 프로젝트는 별도 SDK/Gradle 이미지와 오프라인 테스트 명령이 필요하다. 저장소마다 직접 검증할 것.

```text
/dev lionfrnd-pyd/ai-company README의 설치 설명을 개선하고 테스트를 유지해줘
/devlist
/devshow 1
/devdiff 1
/devapprove 1 <devshow에 표시된 전체 40자리 SHA>
/devpublish 1
/devevents 1
```

/devreject 1 로 반려 가능. 개발 ID는 일반 업무 ID와 별도. RUNNING → REVIEW → APPROVED → PUBLISHING → PUBLISHED. 실패 또는 반려 시 기록 보존. 등록 실패/중단 시 GitHub에서 브랜치/PR 실제 상태를 수동 확인한다. 자동 재등록, 자동 병합, 배포 없음. PR 등록은 CEO 승인과 별도 명령을 요구한다.

개발 사본에서 .git을 제외한 파일만 Docker에 제공. 컨테이너에 호스트 HOME, GitHub 토큰, Docker 소켓을 제공하지 않는다. 테스트는 Git 인덱스에서 내보낸 별도의 소스 사본과 개발 결과가 동일한지 확인한 후 네트워크 차단 및 읽기 전용으로 실행한다. Git에 반영되지 않는 생성 파일이나 무시 파일 변경은 작업 실패로 처리한다. 개발 컨테이너는 모델 호출을 위해 네트워크와 전용 모델 키에 접근하므로 완전한 보안 경계가 아니다. 별도 VM/사용자 계정과 제한된 네트워크, 낮은 API 한도 권장. 외부/민감 저장소 금지. 보호 경로 변경(예: .github, 실제 .env, 키 파일)은 차단하지만 임의 파일에 기록된 비밀까지 탐지할 수 없다. 검토 후에만 PR을 등록한다. 작업 사본은 로컬 data/dev-workspaces에 보존되며 직접 정리해야 한다. 개발/테스트 명령당 15분 제한, 전체 비용 상한은 아님.

테스트는 오프라인 단위 테스트 및 모의 외부 호출. 실제 OpenCode 및 Docker 모델 호출과 GitHub PR 등록은 별도 환경에서 직접 검증해야 한다.
OpenCode CLI: https://opencode.ai/docs/cli/commands/
