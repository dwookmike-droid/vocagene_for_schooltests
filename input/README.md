# Auto Ingest Input

자동 감시 워크플로우 입력 루트다.

실제 운영 시에는 아래 구조가 자동으로 생성되거나 갱신된다.

- `input/inbox/`: 새 원본 파일을 넣는 폴더
- `input/archive/`: 정상 처리된 원본 보관
- `input/review_queue/`: 검수 대기 원본과 보조 파일
- `input/failed/`: 처리 실패 원본과 에러 메시지
- `input/state/`: manifest, processing log

지원 입력 형식:

- `.txt`
- `.md`
- `.csv`
- `.pdf`

실행 예시:

```bash
vocab-review watch input --output-root output
```

한 번만 처리하고 종료:

```bash
vocab-review watch input --once --output-root output
```
