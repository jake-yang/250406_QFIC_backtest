# qfic-backtest

확장 가능한 Python ETF 적립식 백테스트 프로젝트.

기본 철학은 간단합니다:

- 먼저 설정을 확인한다
- 같은 기간, 같은 적립 방식으로 비교한다
- 전략은 계속 추가할 수 있게 만든다

v1 기본 비교군:

- `TQQQ` 월 정액 적립
- `S&P500` 월 정액 적립 (`SPY` 프록시 사용)

## 설치

```bash
pip install -e .
```

Streamlit까지 쓰려면:

```bash
pip install -e .[streamlit]
```

## 첫 실행

```bash
# CLI
qfic-backtest examples/01_basic_dual_benchmark.json

# Streamlit GUI
streamlit run src/qfic_backtest/apps/streamlit_app.py
```

## 예제

| 파일 | 설명 |
|---|---|
| `examples/01_basic_dual_benchmark.json` | SOXL 전략을 TQQQ / S&P500 월 적립과 비교 |

## 아키텍처

```text
apps/          CLI, Streamlit
  ↓
config/        JSON 로딩, 검증, 기본값 주입
  ↓
strategies/    전략 레지스트리, 비교 프리셋
  ↓
core/          스케줄 생성, 시뮬레이션, 지표 계산
  ↓
data/          가격 데이터 provider
  ↓
reporting/     설정 요약, CLI 출력, 비교 테이블
```

## 핵심 기능

- 설정 중심 UX: 결과보다 먼저 실행 설정을 요약해서 보여줍니다.
- 월 적립식 백테스트: 동일한 투자 기간 동안 전략과 비교군을 함께 실행합니다.
- 기본 비교군 2종:
  - `TQQQ` 월 정액 적립
  - `S&P500` 월 정액 적립
- 확장 가능한 전략 레지스트리: 이후 `QQQ`, 멀티자산, 리밸런싱 규칙을 추가할 수 있습니다.
- CLI / Streamlit 공용 엔진: 같은 시뮬레이션 로직을 두 인터페이스가 공유합니다.

## Streamlit에서 먼저 보여주는 설정값

결과를 보기 전에 다음 값을 먼저 확인할 수 있습니다.

- 시나리오 이름
- 시작일
- 총 투자 연수
- 적립 금액
- 적립 주기
- 리밸런스 방식
- 타깃 전략 자산 비중
- 활성화된 비교군
- 인플레이션 가정
- 데이터 소스

## 테스트

```bash
pytest -q
```

현재 테스트는 다음을 검증합니다.

- 설정 로딩과 기본 비교군 주입
- 비중 검증
- 월 스케줄 길이
- `TQQQ` 동일 전략과 기본 비교군 일치
- `S&P500` 동일 전략과 기본 비교군 일치
- CLI 출력에서 설정 요약 우선 표시
- 예제 시나리오 end-to-end 실행

## 데이터 주의사항

- v1 기본 데이터는 로컬 CSV fixture 예제로 구성되어 있습니다.
- 실제 시장 데이터 연동은 이후 버전에서 provider를 추가하는 방식으로 확장합니다.
- 배당, 세금, 슬리피지, 환전, 체결 비용은 v1 범위에 포함되지 않습니다.

## 한계

이 프로젝트는 현재:

- 연구용 백테스트 뼈대입니다.
- 월 적립, contribution-only, 고정 비중 전략에 집중합니다.
- 실전 투자 의사결정 엔진이 아닙니다.

## More Strategies

다음 전략들을 이후에 자연스럽게 추가할 수 있도록 구조를 열어두었습니다.

- `QQQ` 비교 프리셋
- 다중 ETF 고정 비중 포트폴리오
- 연 적립식
- 추가 리밸런싱 규칙
- 전략 번들 / 프리셋 저장

## Roadmap

자세한 버전 로드맵은 [docs/roadmap.md](/Users/jake/Pycharm/260406_QFIC_backtest/docs/roadmap.md) 에 정리합니다.

## How To Add A Strategy

1. `strategies/registry.py`에 새 전략 정의를 추가합니다.
2. 필요한 파라미터를 config schema에 연결합니다.
3. 공용 simulator 계약을 유지한 채 builder를 추가합니다.
4. example JSON과 테스트 케이스를 함께 추가합니다.

## 라이선스

MIT License.
