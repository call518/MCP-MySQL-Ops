# 설정 안내

[한국어 README](../README.ko.md) · [English](configuration.md)

## MySQL 연결

MCP 서버 프로세스의 환경 변수 기본값입니다. Compose의 예제 값은 다를 수 있습니다.

| 변수 | 기본값 | 용도 |
| --- | --- | --- |
| `MYSQL_HOST` | `localhost` | MySQL 호스트 이름 또는 주소 |
| `MYSQL_PORT` | `3306` | MySQL 포트 |
| `MYSQL_USER` | `root` | MySQL 계정 |
| `MYSQL_PASSWORD` | 빈 문자열 | 계정 비밀번호 |
| `MYSQL_DATABASE` | `mysql` | 기본 데이터베이스 |

운영 환경에서는 필요한 권한만 부여한 전용 계정을 사용합니다. 실제 인증 정보를 담은
`.env`, MCP 설정, 문서 또는 이미지를 저장소에 올리지 마세요.

### 읽기 전용 동작

1. 도구는 미리 정의한 `SELECT`, `SHOW`, `EXPLAIN FOR CONNECTION`을 사용합니다.
   값은 매개변수로 전달하고 정렬은 정해진 SQL 조각에서 선택합니다.
   `SHOW CREATE TABLE`의 테이블 이름은 백틱으로 감싸고 내부 백틱은 두 번 씁니다.
2. 연결할 때마다 `SET SESSION TRANSACTION READ ONLY`를 실행합니다.
   테스트에서 데이터 변경, 일반 테이블 생성·변경·삭제·초기화, 사용자 생성과
   `SELECT ... FOR UPDATE`가 오류 1792로 거부됩니다. 이 모드에서도 `SET GLOBAL`은 차단되지 않습니다.
3. 최종 접근 범위는 MySQL 계정 권한에 달려 있습니다. 쓰기 권한을 제외하세요.

### 최소 권한 계정

DB 관리자가 필요한 항목만 골라 적용하는 예시입니다. 실제 암호와 허용할 접속 호스트,
기본 DB를 포함한 대상 DB 이름으로 각 자리표시자를 바꾸세요.

```sql
CREATE USER 'mcp_ro'@'<HOST>' IDENTIFIED BY '<PASSWORD>';
GRANT SELECT ON <DATABASE>.* TO 'mcp_ro'@'<HOST>';
GRANT SELECT ON performance_schema.* TO 'mcp_ro'@'<HOST>';
GRANT PROCESS ON *.* TO 'mcp_ro'@'<HOST>';
GRANT SELECT ON mysql.user TO 'mcp_ro'@'<HOST>';
```

| 권한 | 없을 때의 영향 |
| --- | --- |
| 기본 DB 접근 | 연결 시 오류 1044가 발생할 수 있습니다. |
| `performance_schema` 대상 테이블 SELECT | SQL 요약, 테이블 입출력, 8.x 데이터 잠금 등에서 오류 1142가 발생할 수 있습니다. |
| `PROCESS` | 다른 세션 조회 및 InnoDB 진단이 제한될 수 있습니다. |
| `mysql.user` SELECT | 계정 목록 조회가 거부됩니다. |

`PROCESS`는 다른 세션의 SQL을, `mysql.user` 조회 권한은 비밀번호 해시를 노출할 수 있습니다.
`get_user_list`는 SQL 안에서 해시를 가립니다. 필요 없는 권한은 생략하세요.

- 복제 및 바이너리 로그 상태에는 `REPLICATION CLIENT` 또는 동등한 권한이 필요합니다.
- 잠금 대기와 중복 인덱스는 `sys` 뷰 및 원본에 대한 접근이 필요합니다.
- 슬로우 로그 테이블에는 `mysql.slow_log` SELECT, 뷰 정의에는 `SHOW VIEW`가 필요할 수 있습니다.
  다른 계정의 부여 권한을 보려면 MySQL 권한 테이블 접근이 필요합니다.

## 전송 방식

기본값은 stdio(표준 입출력)입니다. HTTP는 저장소에서 다음 명령으로 시작합니다.

```bash
uv run mcp-mysql-ops --type streamable-http --host 127.0.0.1 --port 8000
```

대응하는 환경 변수는 `FASTMCP_TYPE`, `FASTMCP_HOST`, `FASTMCP_PORT`이며 명령행 값이 우선합니다.
HTTP 서버는 상태를 유지하지 않습니다(`stateless_http=True`). `Mcp-Session-Id`를 발급하지 않고
클라이언트가 보낸 값도 무시합니다. 서버 재시작 후에도 새 요청을 처리할 수 있습니다.
`/mcp`에 대한 GET과 DELETE는 405를 반환합니다. 서버가 시작하는 요청, 비동기 알림,
스트림 재개 등 세션이 필요한 기능은 지원하지 않습니다.

## HTTP 인증

격리된 로컬 환경 밖으로 공개하기 전에 다음 두 값을 함께 설정합니다.

```dotenv
REMOTE_AUTH_ENABLE=true
REMOTE_SECRET_KEY=<RANDOM_SECRET>
```

클라이언트는 `Authorization: Bearer <RANDOM_SECRET>`을 보냅니다.
원격 연결에는 신뢰할 수 있는 리버스 프록시에서 HTTPS를 구성하세요.

## Docker 로컬 파일

새로 복제한 저장소에서 다음 명령을 실행합니다.

```bash
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 .env mcp-config.json.http.local
```

두 로컬 파일은 Git이 무시합니다. Bearer 인증을 켜면 MCPO 로컬 설정의 토큰과
`.env`의 `REMOTE_SECRET_KEY`를 일치시키세요. 추적되는 템플릿에는 자리표시자만 사용합니다.
기본 포트 바인딩 주소는 `127.0.0.1`입니다. 인증, TLS와 네트워크 접근 제어를 구성한 뒤에만
`DOCKER_BIND_ADDRESS`를 변경하세요.

<a id="mysql-compatibility"></a>

## MySQL 버전 호환성

프로젝트의 지원 목표는 MySQL 5.7.9 이상과 8.0 이상입니다.
아래 값은 [테스트 환경](development.ko.md#local-checks)의 세 서버에 동일한
[monitoring.cnf](../mysql/conf.d/monitoring.cnf)를 적용해 확인했습니다.
이미지 태그가 가리키는 패치는 바뀔 수 있습니다. 이번 실행에서 최소 패치 버전, 그 외 릴리스,
관리형 서비스는 검증하지 않았습니다.

| 확인 항목 | 5.7.44-log | 8.0.46 | 8.4.11 |
| --- | --- | --- | --- |
| 도구 호출 검증 수(직접 연결 / ProxySQL 3.0.13) | 54 / 54 | 54 / 54 | 54 / 54 |
| 활성 Consumer(수집 항목) / 전체 | 15 / 15 | 16 / 16 | 16 / 16 |
| 활성 및 시간 측정 wait/synch 계측 항목 / 전체 | 261 / 261 | 339 / 339 | 342 / 342 |
| 활성 및 시간 측정 stage/sql 계측 항목 / 전체 | 120 / 120 | 119 / 119 | 119 / 119 |
| 활성 메모리 계측 항목 / 전체 | 376 / 376 | 502 / 502 | 508 / 508 |
| SQL별 CPU 수집 | 항목 없음 | YES | YES |
| information_schema_stats_expiry | 변수 없음 | 0 | 0 |
| 슬로우 로그 / 출력 / 기준 초 / 최소 검사 행 수 | ON / FILE,TABLE / 1 / 0 | ON / FILE,TABLE / 1 / 0 | ON / FILE,TABLE / 1 / 0 |

세 버전 모두 SQL·단계·트랜잭션·대기 이력과 테스트용 슬로우 쿼리 1건씩을 기록했습니다.
전체 로컬 테스트는 715개가 통과했습니다. 경고 11건은 5.7의 InnoDB 잠금 테이블 사용 중단 예고입니다.
별도로 5.7.44의 기동 로그에는 알 수 없는 `loose-` 설정 두 개에 대한 경고가 남았고 서버는 정상 기동했습니다.
테스트 서버 세 대와 별개로 실행 중인 예제 서버(8.4.13)에서도 수집 항목 16개가 모두 활성화됐습니다.

도구 호출 검증에는 빈 결과와 버전 요건을 안내하는 응답도 포함됩니다. 단일 서버로는 실제 복제,
장애 조치, 복구 성공 여부나 모든 권한 조합을 확인할 수 없습니다.

- [SQL별 CPU](https://dev.mysql.com/doc/relnotes/mysql/8.0/en/news-8-0-28.html)는 8.0.28부터,
  [통계 캐시 만료 설정](https://dev.mysql.com/doc/refman/8.0/en/mysql-nutshell.html)은 8.0.3부터 가능합니다.
  이 두 옵션에만 [loose- 접두사](https://dev.mysql.com/doc/refman/8.4/en/option-modifiers.html)를 사용합니다.
  서버가 모르는 옵션은 경고 후 건너뛸 수 있습니다. 테스트에서 실제 항목 유무와 설정값을 확인합니다.
- 5.7의 `get_statement_cpu`, `get_error_log`는 필요한 버전을 안내합니다.
  [Performance Schema 오류 로그](https://dev.mysql.com/doc/relnotes/mysql/8.0/en/news-8-0-22.html)는
  8.0.22 이상과 호환되는 로그 출력 구성이 필요합니다. `get_user_privileges`의 직접 부여 권한은
  세 버전 모두 조회하며 역할 권한 확장은 이번 테스트 계열 중 8.x에서만 지원합니다.
- 5.7에서 `get_lock_monitoring`은 경합 중인 데이터 잠금만 표시합니다.
  연결 조회는 각 계열의 5.7.39 또는 8.0.22 이전에 Information Schema를 사용합니다.
  복제 상태는 8.0.22부터 SHOW REPLICA STATUS, 바이너리 로그 위치는 8.4부터 SHOW BINARY LOG STATUS를 사용합니다.
- [로컬 예제](../README.ko.md#로컬-compose-모니터링)도 같은 파일을 사용합니다.
  외부 서버는 관리자가 따로 설정해야 합니다. 상세 계측을 켜기 전에 부하와 로그 접근·보관 정책을 검토하세요.
