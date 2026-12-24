# WSP 리서치 허브 관리

공개 페이지는 ai-concepts/wsp.html이다. AI Concepts 홈의 WSP 리서치, 기술정보 검색의 WSP 검증 실험, 기존 Weight-Space Programming 문서에서 연결된다.

## 논문 추세 갱신

Python 3.11 이상에서 ai-daily-routine 폴더를 기준으로 실행한다.

```sh
python scripts/build-wsp.py --refresh
python -m unittest discover -s scripts/tests
```

- [arXiv API](https://export.arxiv.org/api/query)를 이용한다. 2026년 11월 2일 [초기 보고](https://rikiyat.github.io/blog/weight-space-programming/) 이후 제목 또는 초록에서 `weight-space programming`, `model editing`, `model merging`, `weight space learning`, `low-rank adaptation`, `machine unlearning` 문구를 각각 검색한다. 검색 결과에는 해당 방법을 비교 대상으로 인용한 논문도 들어갈 수 있다.
- 최초 제출일(UTC)을 월요일부터 일요일까지 묶는다. 색인 지연과 재분류를 반영하기 위해 전 기간을 다시 조회한다. 논문 ID에서 버전 접미사를 제거하고 동일 논문이 여러 분야에 잡히면 분야별로 한 번씩 센다. 누적은 시작일 이후 합계다. 점선은 진행 중인 주로 증감 비교에서 제외한다.
- 중복, 일부 페이지 누락, 빈 분야, 잘못된 브리핑 참조가 있으면 검증 단계에서 갱신을 중단한다. 실패했다면 이전 집계를 유지하고 원인을 확인한다. 전체 문구와 집계 방법을 바꾸면 과거와 직접 비교할 수 없으므로 변경일과 새 기준을 알린다.
- `snapshot.json`은 원문 ID와 제목, 검색 분야, 최초 제출일을 담는다. `--refresh` 없이 실행하면 저장된 자료로 사이트의 `data/wsp.js`만 재생성한다. 출력 대상은 site-pages, 없으면 나란히 있는 ai-concepts다. `--pages 경로`로 지정할 수 있다.
- ROUTINE.md에 갱신 절차가 있다. sync-catalog.sh는 저장된 집계를 검증해 내보낸다. 페이지의 다시 읽기는 배포된 자료를 확인하며, CSV에는 여섯 분야의 주별 신규 건수를 모두 담는다. 별도 서비스나 예약 작업은 필요 없다.

## 분야와 브리핑 편집

- `fields.json`에서 설명과 관련 문서, 기본 모델 및 실험 예시를 각각 관리한다. test는 예시를 그대로 쓰는 경우, check는 사용자가 모델과 조건을 수정한 경우에 쓸 검증 지침이다. 첫 항목은 WSP이며 alternate는 반복 응답 예시다. 아이콘 이름은 wsp.js의 icons와 맞춘다.
- `briefings.json`에 원문을 확인한 논문의 id, 분야 label, 한국어 headline, 실험 조건과 한계를 담은 summary, 요청문에 넣을 prompt를 기록한다. 등록된 논문은 날짜순으로 보인다. 저자 보고와 직접 실험을 구분한다. 기간별 해석은 wsp.js의 흐름 읽기에서 출처와 날짜를 명시해 보완한다.
- 편집한 뒤 `python scripts/build-wsp.py`를 실행한다. 사이트의 집계 기준 창과 그래프, 브리핑의 원문 및 프롬프트 추가를 확인한다. 페이지에서 입력한 모델 정보는 외부로 보내지 않는다. 체크리스트와 영상 평가, 내 서재의 논문 ID와 마지막 확인 목록은 브라우저에 저장한다.

[가중치 편집 검증 영상과 실험](../scripts/vision-reels/art/wsp-lab/README.md)의 계산 코드는 논문 집계와 별개로 유지한다.


## 다음 방문에서 확인할 내용

1. 내 서재에서 전체 목록을 확인 완료로 표시한다. 다음에 집계가 갱신되면 당시 목록에 없던 논문 ID가 새 논문으로 표시된다. 나중에 색인된 과거 논문도 포함한다. 개정판은 같은 ID로 묶는다.
2. 제목, 분야, arXiv ID로 검색하고 북마크로 저장한다. 서재 내보내기로 현재 집계에 남아 있는 저장 논문과 검증 질문을 Markdown으로 받을 수 있다. 저장 정보는 브라우저와 사이트 주소별로 분리된다.
3. 그래프에서 분야 이름을 켜고 끄거나 분야 카드에서 WSP와 직접 비교한다. 범례의 기본 세 분야는 WSP와 모델 편집, 모델 병합이다. fields.json의 첫 여섯 항목은 build-wsp.py의 TERMS와 같은 순서를 사용한다.
