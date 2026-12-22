# MySQL 운영 및 모니터링 MCP 서버

[English](README.md) · [연결 및 권한 설정](docs/configuration.ko.md) · [사용 예](docs/usage-guide.ko.md)

MCP-MySQL-Ops는 Model Context Protocol(MCP, 모델 컨텍스트 프로토콜)을 통해
클라이언트가 MySQL 한 대를 조회하도록 지원합니다. 이 소스에는 읽기 전용 도구 55개가 등록되어 있습니다.
배포된 패키지나 이미지의 버전에 따라 목록이 다를 수 있습니다. 여러 서버에 연결하려면 서버별로
MCP 프로세스와 연결 설정을 분리하세요.

[도구 55개 사용법](docs/usage-guide.ko.md#tools) ·
[운영 시나리오](docs/usage-guide.ko.md#scenarios) ·
[슬로우 쿼리와 잠금 대기 실습](docs/usage-guide.ko.md#labs) ·
[결과 판독](docs/usage-guide.ko.md#results)

## 시작하기

MySQL 5.7.9 이상 또는 8.0 이상에서 접근 가능한 DB와 전용 조회 계정을 준비합니다.
아래 실행 방법 중 하나를 선택합니다.

### Claude Desktop에서 MCPB 설치

1. [GitHub Releases](https://github.com/call518/MCP-MySQL-Ops/releases)에서 해당 버전의
   `mcp-mysql-ops-<version>.mcpb`를 받습니다.
2. Claude Desktop에서 **Settings → Extensions → Advanced settings → Install Extension**을 선택합니다.
3. Claude Desktop에서 접근 가능한 MySQL 호스트와 비밀번호를 입력하고 포트, 사용자, 기본 DB를 확인합니다.
4. 새 대화에서 MySQL 버전과 가동 시간을 물어봅니다. [설치 안내](docs/claude-desktop-guide.ko.md)

### OpenWebUI와 Docker Compose 사용

![MCP 클라이언트가 MCP-MySQL-Ops를 통해 MySQL에 연결하는 경로와 선택 사항인 MCPO 프록시](img/MCP-Workflow-of-Quickstart-Tutorial.png)

Claude Desktop은 MCPB 설치 시 stdio를 사용합니다. 이 예제에서 OpenWebUI는
Streamable HTTP로 MCP 서버에 직접 연결합니다. 점선으로 표시한 MCPO 경로는
선택 사항입니다. 이 서버는 그림에 표시된 별도의 SSE 전송 방식을 지원하지 않습니다.

Git, Docker Compose 플러그인과 도구 호출을 지원하는 모델 제공자가 필요합니다.
새로 복제한 저장소에서 다음 명령으로 설정 파일을 준비합니다.

```bash
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 mcp-config.json.http.local
openssl rand -hex 32
```

생성한 값을 로컬 `.env`의 `WEBUI_SECRET_KEY`에 저장하고 `MYSQL_*` 설정을 확인합니다.
기본 구성은 예제 DB를 생성합니다. 기존 서버를 사용하는 경우 [외부 DB 설정](docs/openwebui-guide.ko.md#use-an-existing-mysql-server)을 따릅니다.

```bash
docker compose up -d
docker compose ps
```

기본 호스트 주소는 `127.0.0.1`입니다. OpenWebUI는 3004, MCP 서버는 18004,
MCPO는 8004, 예제 MySQL은 13306 포트를 사용합니다.
MCPO는 MCP 도구를 OpenAPI로 제공하는 선택 구성 요소입니다. 생략하려면 위의 시작 명령 대신
`docker compose up -d mysql mysql-init-data mcp-server open-webui`를 실행합니다.

1. `http://localhost:3004`에서 관리자 계정을 만들고 **Settings → Admin → Connections**에서
   모델 제공자를 연결합니다. 기본 `DEFAULT_MODEL_PARAMS={"reasoning_effort":"none"}`는 Chat Completions용입니다.
   기존 볼륨에서는 저장된 Model Defaults도 확인합니다.
2. **Settings → Admin → Tools → Integrations → External Tool Servers**에서
   MCP (Streamable HTTP)를 선택하고 `http://mcp-server:8000/mcp`를 등록합니다.
   격리된 기본 구성에서는 인증을 None으로 설정합니다.
3. **Admin → System → Interface → Chat**에서 Tool Search와 Defer Built-in Tools를 켜고
   Deferral Threshold를 0으로 지정합니다. 새 대화의 **Integrations → Tools**에서 연결을 켭니다.
   [다른 모델 설정, 인증, MCPO 및 문제 해결](docs/openwebui-guide.ko.md)

### Python으로 실행

Python 3.12와 uv를 준비하고 실행 환경에서 아래 MySQL 변수를 설정합니다.
배포 패키지는 `uvx --python 3.12 mcp-mysql-ops --type stdio`로 시작합니다.
현재 소스는 저장소에서 다음 두 명령 중 하나로 실행합니다.

```bash
uv run mcp-mysql-ops --type stdio
uv run mcp-mysql-ops --type streamable-http --host 127.0.0.1 --port 8000
```

stdio(표준 입출력)는 클라이언트가 실행하는 로컬 프로세스에 사용합니다.
Streamable HTTP는 `/mcp` 경로를 사용합니다. HTTP는 상태를 저장하지 않으므로
세션 재개와 서버 주도 요청은 사용할 수 없습니다.

## 설정과 보안

명령행 옵션이 환경 변수보다 우선합니다. 다음은 MCP 프로세스의 기본값입니다.

| 환경 변수 | 기본값 및 용도 |
| --- | --- |
| `MYSQL_HOST`, `MYSQL_PORT` | `localhost`, `3306` |
| `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE` | `root`, 빈 비밀번호, `mysql`. 운영에서는 별도 최소 권한 계정 사용 |
| `FASTMCP_TYPE`, `FASTMCP_HOST`, `FASTMCP_PORT` | `stdio`, `127.0.0.1`, `8000`. 각각 `--type`, `--host`, `--port` |
| `MCP_LOG_LEVEL` | `INFO`. `--log-level`로 변경 |
| `REMOTE_AUTH_ENABLE`, `REMOTE_SECRET_KEY` | 기본 비활성, 빈 키. `--auth-enable`, `--auth-disable`, `--secret-key` 지원 |

HTTP를 외부에 노출하기 전에 `REMOTE_AUTH_ENABLE=true`와 임의의 긴 `REMOTE_SECRET_KEY`를 함께 설정하고
클라이언트의 Bearer 인증에 같은 키를 지정합니다. 인증을 켜고 키를 생략하면 HTTP 서버가 시작되지 않습니다.
MCPO 사용 시 `MCPO_CONFIG_FILE`로 지정한 로컬 설정도 맞춥니다. 실제 키와 비밀번호는 커밋하지 마세요.

Compose의 포트와 주소는 `DOCKER_BIND_ADDRESS`, `DOCKER_EXTERNAL_PORT_OPENWEBUI`,
`DOCKER_EXTERNAL_PORT_MCP_SERVER`, `DOCKER_EXTERNAL_PORT_MCPO_PROXY`로 설정합니다.
예제 MySQL 초기화에는 `MYSQL_VERSION`, `MYSQL_ROOT_HOST`, `MYSQL_ROOT_PASSWORD` 등
[환경 변수 목록](README.md#environment-variables-1)을 확인하세요.

서버는 연결마다 읽기 전용 트랜잭션을 설정합니다. 임의 SQL과 변경 작업은 지원하지 않습니다.
기본 DB 및 대상 스키마 접근 권한을 확인하고, 필요한 도구에만 추가 권한을 부여하세요.

- Performance Schema(성능 스키마)의 테이블 읽기 권한과 해당 계측 설정을 확인합니다.
  잠금 대기 관계와 중복 인덱스는 `sys` 뷰와 원본 접근이 필요합니다.
- 다른 세션과 InnoDB 상태에는 `PROCESS`, 복제와 바이너리 로그에는 `REPLICATION CLIENT` 등이 필요할 수 있습니다.
- `mysql.user` 읽기 권한은 인증 해시 접근을 허용합니다. 계정 목록에서는 SQL 안에서 해시를 가립니다.
  타 계정의 권한 확인에는 권한 테이블 접근, 뷰 정의에는 `SHOW VIEW`가 필요할 수 있습니다.
- 실행 계획, 엔진 상태, 세션, 로그, 정의에 SQL·계정·행 데이터·경로가 포함될 수 있습니다.
  `include_sql`, `include_message`, `include_body` 기본값은 false입니다. 신뢰할 수 있는 클라이언트에서만 사용하세요.

## 로컬 Compose 모니터링

예제 서버(`mysql:8`)와 통합 테스트 서버 세 대가 같은 [monitoring.cnf](mysql/conf.d/monitoring.cnf)를
읽기 전용으로 마운트합니다. `MYSQL_VERSION`은 예제 컨테이너 이름에만 쓰입니다.
버전 비교에는 예제 데이터 디렉터리를 공유하지 않는 [테스트 환경](docs/development.ko.md#local-checks)을 사용하세요.

MySQL 5.7.44, 8.0.46, 8.4.11에서 기존 도구 54개를 직접 연결과 ProxySQL 경유로 확인했습니다.
추가된 `get_configuration_advisor`도 5.7, 8.0, 8.4에서 두 연결 방식으로 검증했습니다.
5.7의 SQL별 CPU 및 오류 로그 도구는 필요한 버전을 안내합니다.
[버전별 실측 결과와 제약](docs/configuration.ko.md#mysql-compatibility)을 참고하세요.

공통 설정은 대기·단계·SQL·트랜잭션 이력과 메모리 계측을 켜고 1초를 초과한 쿼리를 FILE과 TABLE에 기록합니다.
SQL별 CPU는 8.0.28 이상, 통계 캐시 만료 시간 설정(`information_schema_stats_expiry=0`)은 8.0.3 이상에서
적용됩니다. 이전 버전에서는 두 선택 옵션에 대한 경고가 발생할 수 있습니다.
상세 계측은 부하를 늘리고 로그에 민감한 SQL이 남을 수 있습니다. 외부 DB용 Compose는 설정을 바꾸지 않습니다.

파일을 변경한 뒤 저장소 루트에서 예제 MySQL만 재생성합니다. 연결이 끊기고 메모리 이력이 초기화되며 데이터 볼륨은 유지됩니다.

```bash
docker compose up -d --no-deps --force-recreate --wait mysql
```

`get_monitoring_capabilities`로 설정을 확인한 다음 예제 서버에 연결한 MySQL 클라이언트에서
아래 SQL을 실행합니다. `get_statement_cpu`, `get_slow_log`와 이력 도구로 결과를 확인합니다.
로그 테이블에는 SELECT 권한이 필요합니다.

```sql
SELECT BENCHMARK(50000, SHA2('monitoring-test', 256)), SLEEP(1.1);
```

이력 버퍼는 오래된 이벤트부터 덮어씁니다. SQL 이력의 Performance Schema 스레드 ID인
`thread_id`와 `event_id`를 단계 조회의 `thread_id`와 `statement_event_id`에 각각 전달하세요.
원문은 `include_sql=true`로 요청할 수 있습니다. DDL 진행률은 실행 중인 InnoDB ALTER TABLE의
계측 가능한 단계에만 표시되고 완료 전까지 추정 작업량이 달라질 수 있습니다.

## 등록 도구 55개

| 도구 | 조회 범위와 제약 |
| --- | --- |
| `get_server_info`, `get_mysql_config`, `get_monitoring_capabilities` | 서버 버전, 설정, 조회 가능한 데이터 원본과 계측 상태 |
| `get_server_status`, `get_server_health`, `get_server_metrics` | 기본 전역 상태, 상태 요약, 모니터링 트래픽을 포함한 1~60초 구간 변화율. 세션 범위는 새 연결 기준 |
| `get_configuration_advisor` | 전역 설정과 1~60초간의 지표 변화를 비교해 연결, 임시 테이블, 버퍼 풀, Redo 로그, 캐시 및 내구성 점검 항목을 제시합니다. 설정은 변경하지 않습니다. |
| `get_active_connections`, `get_connection_info`, `get_connection_summary` | 활성·유휴 세션, 현재 상태 지속 시간, 연결 분포 |
| `get_statement_history`, `get_statement_stages`, `get_transaction_history`, `get_wait_history`, `get_ddl_progress` | 최근 SQL, 실행 단계, 완료된 트랜잭션, 유휴 상태를 제외한 대기 이력, 실행 중인 InnoDB ALTER TABLE 진행률 |
| `get_transactions`, `get_lock_monitoring`, `get_lock_waits`, `get_metadata_locks` | 열린 InnoDB 트랜잭션, 데이터 잠금, 차단 관계, 메타데이터 잠금 요청. 5.7에서는 경합 중인 데이터 잠금만 표시 |
| `get_innodb_status`, `get_innodb_metrics`, `get_buffer_pool_stats` | 최근 교착 상태 기록이 있으면 포함하는 엔진 상태, 지표 수집 여부, 버퍼 풀 페이지 |
| `get_database_list`, `get_current_database_info`, `get_table_list`, `get_table_schema_info` | 접근 가능한 DB, 기본 DB 정보, 테이블, 열, 인덱스, 외래 키 |
| `get_table_ddl`, `get_partition_info`, `get_stored_objects` | 테이블·뷰 정의, 파티션, 저장 객체. include_body로 조회 가능한 SQL 본문 포함 |
| `get_database_size_info`, `get_table_size_info`, `get_tablespace_info`, `get_storage_growth` | DB·테이블 크기 추정치, 테이블스페이스 할당량, 동일 서버·DB의 이전 snapshot 대비 변화 |
| `get_index_usage_stats`, `get_unused_indexes`, `get_redundant_indexes` | 고유 값 수 추정치, 열마다 반복 표시되는 인덱스 단위 조회 횟수, 조회 기록이 없거나 중복되는 후보 |
| `get_slow_queries`, `get_slow_log` | 누적·평균·최대 시간 또는 횟수 순 SQL 요약. 로그 조회는 TABLE 기록 활성화와 mysql.slow_log 접근 필요 |
| `get_query_execution_plan`, `get_full_table_scans`, `get_statement_errors`, `get_statement_cpu` | 백엔드 연결 ID로 실행 중인 SQL의 EXPLAIN 조회, 스캔 지표, SQL별 오류와 CPU. CPU는 8.0.28 이상 및 events_statements_cpu 필요 |
| `get_table_io_stats`, `get_file_io_stats`, `get_wait_events`, `get_memory_usage` | 테이블·파일 입출력, 누적 대기, 전역·스레드별 계측 메모리 |
| `get_user_list`, `get_user_privileges`, `get_security_audit` | 계정 설정, SHOW GRANTS 및 8 이상에서 지정한 역할의 권한 확장, 일부 정적 권한과 계정 위험 점검 |
| `get_replication_status`, `get_group_replication_status`, `get_gtid_status` | 복제 채널 상태·오류·지연, 그룹 구성원, GTID 집합 |
| `get_binary_logs`, `get_backup_readiness`, `get_error_log` | 바이너리 로그 파일·위치·보존 설정, 내구성 설정, Performance Schema 최근 오류(8.0.22 이상) |

## 결과 해석과 문제 해결

- 연결 도구는 5.7.39 또는 8.0.22 이전의 각 계열에서 Information Schema(정보 스키마)를 사용합니다.
  권한, 설치 구성, 계측 상태에 따라 결과가 제한됩니다. RDS와 Aurora에서는 서비스별 허용 범위를 확인하세요.
- `database_name`은 SQL 요약의 기본 스키마, 테이블 입출력과 데이터 잠금의 객체 스키마를 필터링합니다.
  이 세 도구에서 생략하면 스키마 전체가 대상입니다. 활성 세션은 `db_filter`를 사용합니다.
- `scope="session"`은 새 조회 연결의 상태입니다. SQL 요약은 빠른 쿼리도 포함하며
  `sort_by`는 `total`, `average`, `maximum`, `count` 중에서 선택합니다.
- 신규 목록 도구의 `limit`은 기본 20행이며 1~500행을 지원합니다. 로그 정렬과 엔진 상태 조회는 비용이 클 수 있습니다.
  계측이 꺼졌거나 누락된 경우 빈 결과나 0이 나올 수 있습니다. 조회 횟수만으로 인덱스 삭제 여부를 결정하지 마세요.
- 같은 권한으로 이전 결과의 `snapshot` 객체를 `previous`에 전달해 크기를 비교합니다. 서버는 이력을 저장하지 않습니다.
  호스트 디스크 여유 공간과 실제 백업·복구 성공 여부는 외부 자료로 확인해야 합니다.

## 개발과 테스트

Git 저장소에서 개발 의존성을 설치한 뒤 전체 또는 필요한 테스트를 선택합니다.
pytest와 CI 모두 `tests/`에서 테스트를 자동 탐색합니다. 단위 테스트에는 전송 방식과
Markdown 내부 링크 검사가 포함됩니다. 전체·통합 테스트는 Docker에서 MySQL 5.7, 8.0, 8.4를
직접 연결과 ProxySQL 경유로 검사합니다.

```bash
# 최초 개발 의존성 설치
uv sync --extra dev

# 전체 테스트
uv run pytest -ra

# 단위 테스트만 실행 (Docker 불필요)
uv run pytest -m "not integration" -ra

# 통합 테스트만 실행
uv run pytest -m integration -ra

# 특정 MySQL 버전만 선택
uv run pytest -m integration -k MySQL8.0 -ra
```

pytest는 필요할 때 테스트 환경을 시작하고 정리합니다. 이미 실행 중인 환경을 재사용할 때는
`-ra` 요약에서 건너뛴 항목을 확인하세요. GitHub Actions에서 MySQL이나 ProxySQL에
접근할 수 없으면 해당 검사가 실패합니다.

테스트용 로컬 포트는 3357, 3380, 3384와 6357, 6380, 6384입니다.
[개발 안내](docs/development.ko.md) · [보안 정책](SECURITY.md) · [MIT 라이선스](LICENSE)

### 릴리스 게시

저장소에서 릴리스 커밋에 annotated tag(주석이 있는 태그)를 만들고 push합니다.
`X.Y.Z`를 릴리스 버전으로 바꿉니다.

```bash
git tag -a X.Y.Z -m X.Y.Z && git push origin X.Y.Z
```

`CHANGELOG.md`는 Git 추적 대상에서 제외하는 생성 파일입니다. GitHub Actions가 TestPyPI와 PyPI에
패키지를 게시하기 전에 push한 태그까지의 변경 이력을 생성하고, 해당 태그의 GitHub Release에
MCP Bundle과 함께 첨부합니다.
