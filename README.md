# AI Company OS · v0.1

CEO(사람)가 업무를 지시하면 COO가 전략기획 및 개발 Agent에 위임하고 결과를 종합하는 초기 MVP입니다.

## Ubuntu 실행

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

API 호출 없이 테스트: `python -m unittest discover -s tests -v`

API 호출 없이 CLI 데모: `python main.py --demo`

실행 예: "카드모닝 신규 기능의 사업성 및 구현 계획을 검토해줘."

## 범위
- COO: 지시 분석, 전문가 호출, 보고
- 전략기획: 사업 가설 및 검증 계획
- 개발: 기술 검토 및 구현 계획
- v0.1은 자문/계획 전용입니다. 실제 웹 검색, 파일 수정, 배포, 지출, 외부 통신, 장기 기억, 정기 실행은 연결하지 않습니다.
- 실행 턴 제한은 비용 상한이 아닙니다. API 프로젝트 예산 및 사용량을 별도로 관리하세요.
- 공개 저장소에 키, 업무 데이터, 개인 정보, 회사 내부 자료를 올리지 마세요.
- 모든 업무는 현재 독립적인 실행이며 대화 기억은 유지하지 않습니다.

공식 SDK: https://openai.github.io/openai-agents-python/
