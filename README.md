# A/S 고객 접수 및 이력 관리

고장 내용과 사진을 등록하고 진행 상태 및 처리 이력을 조회하는 개인 웹 프로젝트입니다. Django로 화면과 요청 처리를 구성하고 MySQL에 접수 내역을 저장합니다.

| 주요 기능 | 동작 |
| --- | --- |
| 접수 목록·상세 | 저장된 고객별 접수 내역과 처리 내용을 조회합니다. |
| 신규 접수·사진 첨부 | 제품 분류와 증상, 사진을 등록합니다. 사진은 파일로 저장하고 DB에는 이미지 경로를 기록합니다. |
| 상태 수정·현황 집계 | 처리 중과 처리 완료 상태를 수정하고, 현황 화면에서 건수를 확인합니다. |

## 기능별 실제 시연

고장 정보와 테스트용 사진을 등록하고 목록·상세에서 확인합니다.

![신규 접수 실제 시연](https://raw.githubusercontent.com/kbh31506-cmd/kbh31506-cmd/7d11a00fc3e6930d40e0ed524532b1f9eeb68fb4/projects/service/docs/demo/runtime-20261230/01-register.gif)

새 파일을 첨부하지 않고 상태를 바꾼 뒤 기존 사진을 확인합니다.

![처리 상태 변경 및 사진 유지 실제 시연](https://raw.githubusercontent.com/kbh31506-cmd/kbh31506-cmd/7d11a00fc3e6930d40e0ed524532b1f9eeb68fb4/projects/service/docs/demo/runtime-20261230/02-status-retention.gif)

2026.12.30 클라우드에서 원본 Django 코드를 실행했습니다. MySQL 연결에 실패해 별도의 SQLite 테스트 DB와 가상 고객 데이터를 사용했습니다. 상태 변경 전후 사진 URL과 파일의 SHA-256 해시가 일치했으며, 상태 집계와 접수 삭제도 확인했습니다. MySQL 환경에서는 재실행하지 못했습니다. [기능별 MP4 및 검증 범위](https://github.com/kbh31506-cmd/kbh31506-cmd/blob/portfolio-data/projects/service/docs/demo/README.md)

## 데이터 흐름과 구현 근거

![요청·SQL·파일 저장 흐름](https://raw.githubusercontent.com/kbh31506-cmd/kbh31506-cmd/7d11a00fc3e6930d40e0ed524532b1f9eeb68fb4/projects/service/docs/diagrams/as-data-flow.png)

Django ORM 모델 대신 `connection.cursor()`로 SQL을 실행합니다. 등록 폼에서 입력값과 파일을 나누어 받고 파일 저장 후 반환된 URL을 `members.profile_image`에 기록합니다. 목록은 `ORDER BY id DESC`로 조회하고 해당 접수 행이 없으면 목록으로 이동합니다. 수정 요청에서는 기존 이미지 URL을 조회한 뒤 새 파일이 없으면 기존 값을 UPDATE에 전달합니다.

![실제 수정 전후 상세 화면](https://raw.githubusercontent.com/kbh31506-cmd/kbh31506-cmd/7d11a00fc3e6930d40e0ed524532b1f9eeb68fb4/projects/service/docs/demo/runtime-20261230/retention-compare.png)

[상세 사례집 및 구현 설명](https://github.com/kbh31506-cmd/kbh31506-cmd/blob/portfolio-data/projects/service/README.md) · [개발 노트](https://github.com/kbh31506-cmd/kbh31506-cmd/blob/portfolio-data/projects/service/NOTES.md)

## 문제 해결

- **상태만 수정해도 사진 유지:** 새 파일을 첨부하지 않고 상태만 바꾸면 기존 사진이 유지되어야 합니다. 수정할 때 기존 URL을 조회하고 새 파일이 있는 경우에만 교체하도록 구현했습니다.
- **상태값 공백 처리:** 조회한 상태에 `strip()`을 적용해 앞뒤 공백을 제거하고 키워드를 기준으로 분류합니다. `처리중`과 `처리중 `가 같은 상태로 집계되는지 테스트했습니다.

관련 구현: [조회·등록·수정 및 현황 집계](moon/views.py) · [화면 템플릿](moon/templates/moonhtml) · [테이블 정의](sql/schema.sql)

## 검증 범위 및 보완할 점

별도 SQLite 환경에서 정상 화면 동작, 존재하지 않는 상세 ID의 목록 이동, CSRF 토큰 없이 보낸 삭제 요청의 HTTP 403 응답, 테스트 행 삭제를 확인했습니다. 사진 파일 자동 정리, 인증·권한, 검색·페이징은 보완할 부분입니다. CSRF 검증은 인증·접근 제어와 별개이며 MySQL 환경의 동작은 검증하지 못했습니다.

## 로컬에서 실행

Python과 MySQL이 필요합니다. 이 저장소는 로컬 시연용입니다. 실제 고객 정보를 입력하거나 접수 화면을 인터넷에 공개하지 마세요.

1. 개발용 MySQL 데이터베이스 `moon_as`를 `utf8mb4`로 만들고, 개발 전용 계정에 이 데이터베이스 권한을 부여합니다. 해당 데이터베이스에서 `sql/schema.sql`을 실행합니다.
2. 가상환경을 만들고 의존성을 설치합니다.

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```
3. 터미널 환경 변수에 DB 접속 정보를 설정한 뒤 실행합니다.

   | 환경 변수 | 기본값 |
   | --- | --- |
   | `MOON_DB_NAME` | `moon_as` |
   | `MOON_DB_USER` | `moon_local` |
   | `MOON_DB_PASSWORD` | 없음. 로컬 계정의 비밀번호를 직접 설정 |
   | `MOON_DB_HOST` / `MOON_DB_PORT` | `127.0.0.1` / `3306` |

   ```bash
   python manage.py migrate
   python manage.py runserver 127.0.0.1:8000
   ```

   브라우저에서 [127.0.0.1:8000](http://127.0.0.1:8000/)을 열고 예시 정보로 신규 접수를 등록해 확인합니다. Django 기본 테이블은 `migrate`로, 접수용 `members` 테이블은 1단계의 SQL로 생성합니다.

원본 프로젝트에 있던 로컬 DB 접속값, 데이터, 첨부 파일, 가상환경은 공개본에 포함하지 않았습니다.

[개별 포트폴리오 PDF](https://cdn.jsdelivr.net/gh/kbh31506-cmd/kbh31506-cmd@8ffd512eb58298bcceb80fff3e8642c4b8bf60ad/projects/service/docs/portfolio/portfolio.pdf)
