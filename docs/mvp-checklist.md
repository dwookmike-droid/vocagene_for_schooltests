# MVP Checklist

## 제품 기준

- [x] 내부 CLI 도구로 포지셔닝 확정
- [x] canonical grouped CLI (`ingest/build`) 확정
- [x] 1차 출력 포맷 `html` 확정
- [x] 기본 시험지 / 관계형 시험지 / 쓰기 훈련지 3개 출력군 확정
- [x] legacy `vocab-to-*` 경로는 compatibility-only로 유지

## 구현 상태

- [x] Python 프로젝트 초기화
- [x] 도메인 모델 분리
- [x] YBM raw text 파서 구현
- [x] review CSV 출력 구현
- [x] CSV directory -> normalized vocab 변환 구현
- [x] 입력 검증 경로 통합
- [x] 기본 시험지 builder / renderer 분리
- [x] 관계형 시험지 builder / renderer 분리
- [x] 쓰기 워크시트 builder / renderer 분리
- [x] grouped CLI application command 구조 정리
- [x] legacy CLI shim 유지
- [x] 샘플 데이터 기반 파서 테스트 작성
- [x] CLI contract / output contract 테스트 작성

## 품질 게이트

- [x] 번호 누락 구간 감지 확인
- [x] 깨진 문자열 감지 확인
- [x] 필수 컬럼 누락 시 에러 메시지 확인
- [x] 객관식 보기 중복 방지 확인
- [x] 학생용/정답지 번호 일치 확인
- [x] 기본/관계형/쓰기 출력 계약 고정
- [x] no partial output on failure 계약 고정
- [x] A4 인쇄용 CSS 포함 확인

## 남은 작업

- [ ] README / project docs를 canonical grouped CLI 기준으로 최종 정리
- [ ] compatibility wrapper surface 최종 축소 여부 점검
- [ ] branch final review 후 정리
