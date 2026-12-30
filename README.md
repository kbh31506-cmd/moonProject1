# A/S 고객 접수 및 이력 관리

고장 내용과 사진을 접수하고, 진행 상태와 이전 처리 내역을 한곳에서 확인하는 개인 웹 프로젝트입니다. Django에서 화면을 만들고 MySQL에 접수 내역을 저장합니다.

| 주요 기능 | 동작 |
| --- | --- |
| 접수 목록·상세 | 저장된 고객별 접수 내역과 처리 내용을 조회합니다. |
| 신규 접수·사진 첨부 | 제품 분류와 증상, 사진을 등록합니다. 사진은 파일로 저장하고 DB에는 이미지 경로를 기록합니다. |
| 상태 수정·현황 집계 | 처리 중과 처리 완료 상태를 수정하고, 현황 화면에서 건수를 확인합니다. |

## 기능별 실제 시연

고장 정보와 테스트용 사진을 등록하고 목록·상세에서 확인합니다.

![신규 접수 실제 시연](https://raw.githubusercontent.com/kbh31506-cmd/kbh31506-cmd/9ae4850233c22398e36069fc92dcaa5d850b7b59/projects/service/docs/demo/runtime-20261230/01-register.gif)

새 파일을 첨부하지 않고 상태를 바꾼 뒤 기존 사진을 확인합니다.

![처리 상태 변경 및 사진 유지 실제 시연](https://raw.githubusercontent.com/kbh31506-cmd/kbh31506-cmd/9ae4850233c22398e36069fc92dcaa5d850b7b59/projects/service/docs/demo/runtime-20261230/02-status-retention.gif)

2026.12.30 원본 Django 코드로 클라우드에서 실제 실행했습니다. MySQL 연결에 실패해 분리된 SQLite 테스트 DB와 가상 고객 데이터를 사용했습니다. 사진 경로와 파일 SHA-256 해시가 상태 변경 전후 동일했고, 상태 집계와 삭제 흐름도 확인했습니다. 이번 검증은 MySQL 환경의 재실행 성공을 의미하지 않습니다. [기능별 MP4 및 검증 범위](https://github.com/kbh31506-cmd/kbh31506-cmd/blob/portfolio-data/projects/service/docs/demo/README.md)

## 문제 해결

- **상태만 수정해도 사진 유지:** 사진을 다시 첨부하지 않은 경우에는 기존 이미지 경로를 유지합니다. 새 파일이 있을 때만 경로를 교체합니다.
- **상태값 공백 처리:** MySQL에서 읽은 상태값의 앞뒤 공백을 제거한 뒤 집계해, `처리중`과 `처리중 `가 같은 상태로 집계되도록 했습니다.

관련 구현: [조회·등록·수정 및 현황 집계](moon/views.py) · [화면 템플릿](moon/templates/moonhtml) · [테이블 정의](sql/schema.sql)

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
