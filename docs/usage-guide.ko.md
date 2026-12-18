# 사용 안내

[한국어 README](../README.ko.md) · [English](usage-guide.md)

[도구별 사용법](#tools) · [운영 시나리오](#scenarios) · [로컬 실습](#labs) · [결과 판독](#results)

<a id="example-queries-by-area"></a>

## 분야별 요청 예시

자연어로 요청하세요. 특정 데이터베이스를 대상으로 할 때는 이름을 포함합니다.
도구 선택은 클라이언트가 담당합니다. 먼저 [버전별 요건](configuration.ko.md#mysql-compatibility)을 확인합니다.
로컬 예제에서는 다음 순서로 요청해 볼 수 있습니다.

- `get_monitoring_capabilities`로 사용 중인 수집 항목과 계측 항목 수를 보여줘.
- `get_statement_cpu`로 누적 CPU 시간이 긴 SQL 패턴 10개를 보여줘. 측정할 수 없다면 이유를 알려줘.
- `get_statement_history`로 최근 SQL을 찾고 해당 결과의 `thread_id`와 `event_id`를
  `get_statement_stages`의 `thread_id`와 `statement_event_id`로 전달해 단계별 시간을 보여줘.
- [예제 쿼리](../README.ko.md#로컬-compose-모니터링)를 실행한 뒤 `get_slow_log`로 기록을 확인해줘.

### 구조 탐색

- 접근 가능한 데이터베이스 목록과 저장 공간 사용량을 보여줘.
- MySQL 서버 버전과 설정을 알려줘.
- test_ecommerce의 테이블과 각 테이블의 크기를 보여줘.
- test_ecommerce의 customers 테이블 구조를 설명해줘.
- 사용자 목록을 확인하고 지정한 계정의 부여 권한을 조회해줘.

### 성능 모니터링

- 현재 활성 연결과 수행 중인 작업을 보여줘.
- MySQL 서버의 성능 지표와 현재 상태를 알려줘.
- 저장 공간을 가장 많이 사용하는 테이블을 찾아줘.
- test_ecommerce의 인덱스별 사용량과 선택도를 비교해줘.
- 현재 서버의 전역 상태 변수를 조회해줘.

### 용량 계획

- 데이터베이스별 저장 공간 사용량을 비교해줘.
- 제공한 스냅샷과 현재 데이터베이스 크기 추정치를 비교해줘.
- 데이터 크기와 인덱스 크기의 비율을 분석해줘.
- test_inventory의 전체 용량 통계를 보여줘.

### 관리 및 유지보수

- 각 MySQL 계정의 접속 허용 호스트를 알려줘.
- test_analytics의 테이블과 스키마 정보를 보여줘.
- 현재 연결 상태와 프로세스 목록을 알려줘.
- test_hr의 테이블 구조와 외래 키 관계를 분석해줘.

<a id="tools"></a>

## 도구별 사용법

인용문 하나를 복사해 MCP 클라이언트에 입력하세요. 결과를 해석하기 전에 호출한 도구와 매개변수를 확인하세요.
[Compose 예제](../README.ko.md#로컬-compose-모니터링)와 다른 서버에서는 `test_ecommerce`를 접근 가능한 DB로 바꾸세요.

- **버전과 권한** — 별도 표시가 없으면 [검증한 MySQL 버전](configuration.ko.md#mysql-compatibility)과 [해당 조회 권한](configuration.ko.md#최소-권한-계정)을 전제합니다. 다른 세션 조회에는 PROCESS 권한이 필요할 수 있습니다. Performance Schema(성능 스키마)는 계측과 수집 항목이 활성화되어야 합니다.
- **입력값** — 필수 표시가 없으면 생략할 수 있습니다. 등호 뒤는 기본값입니다. limit은 양수로 지정하며 기본 20행입니다. 신규 진단 목록은 1~500행을 받습니다. 표시 범위를 벗어난 행이 있을 수 있습니다.
- **조회 범위** — 서버·계정·세션 도구에서 database_name은 연결 DB를 선택합니다. 서버 통계는 해당 DB로 제한되지 않습니다. Digest(SQL 패턴 요약)는 정규화된 SQL별로 집계합니다. 이력은 개별 이벤트를 보관하며 오래된 항목부터 덮어씁니다. 모니터링 쿼리도 포함될 수 있습니다.
- **민감한 결과** — 최종 답변에서 생략해도 SQL 원문, 키 값, 실행 계획, 계정 정보, 경로와 로그가 클라이언트에 전달될 수 있습니다. 신뢰할 수 있는 환경에서만 필요한 원문을 요청하세요.

[서버와 계측](#overview) · [세션·트랜잭션·잠금](#sessions) · [SQL 성능과 실행 이력](#statements) · [InnoDB·메모리·입출력](#engine) · [데이터베이스와 객체 정의](#schema) · [공간과 인덱스](#storage) · [복제·로그·복구](#replication) · [계정과 권한](#accounts)

<a id="overview"></a>

### 서버와 계측

#### `get_server_info` — 서버 식별

**입력** `database_name`

> get_server_info 도구를 사용해 버전, 가동 시간, 기본 스토리지 엔진을 알려줘.

연결 정보에는 설정된 기본값이 표시됩니다. 공유할 때 호스트와 계정 정보는 제외하세요.

#### `get_monitoring_capabilities` — 수집 가능 여부

**입력** 없음

> get_monitoring_capabilities 도구를 사용해 꺼진 수집 항목, 활성 대기 계측 수와 슬로우 로그 출력 위치를 알려줘.

분류별 활성 개수와 시간 측정 개수를 비교하세요. 목록에 보이는 테이블도 조회 권한이 따로 필요할 수 있습니다.

#### `get_mysql_config` — 전역 설정 검색

**입력** `database_name`, `search_term`

> get_mysql_config 도구를 사용해 max_connections를 검색해서 이름이 정확히 일치하는 전역 설정값을 보여줘.

search_term은 LIKE 검색입니다. 설정된 한도와 현재 연결 수를 구분하세요.

#### `get_server_status` — 누적값과 현재값 조회

**입력** `database_name`, `search_term`, `scope=global`

> get_server_status 도구를 사용해 scope=global로 Threads_connected를 조회하고 단위를 설명해줘.

global이 기본입니다. session은 새 모니터링 연결 기준입니다. 이 지표는 현재 연결 개수입니다.

#### `get_server_health` — 현재 부하 점검

**입력** 없음

> get_server_health 도구를 사용해 연결 한도 사용률, 실행 중인 스레드 수, 현재 행 잠금 대기 수를 보여주고 누적 지표는 따로 표시해줘.

중단된 연결과 디스크 임시 테이블 누적값은 기준 시점과 비교하세요. 한 번의 조회로 추세를 판단할 수 없습니다.

#### `get_server_metrics` — 구간 처리량 측정

**입력** `interval_seconds=1`

> get_server_metrics 도구를 사용해 5초간 QPS, TPS와 초당 행 읽기·변경 건수를 측정해줘.

1~60초를 지정합니다. QPS는 모니터링 요청을 포함한 초당 Questions 증가량입니다. TPS는 계측된 초당 트랜잭션 수입니다. 초기화된 구간은 제외하세요.

#### `get_configuration_advisor` — 설정 튜닝 근거 확인

**입력** `category=all`, `interval_seconds=10`

> get_configuration_advisor 도구로 10초간 전체 영역을 점검하고, 관측된 문제와 추가 확인할 항목을 구분해 줘.

> 지금 MySQL 설정에서 성능을 개선하려면 어떤 항목부터 살펴보면 좋을까? 그 이유도 알려줘.

`all` 또는 한 영역을 선택합니다. `connections`는 연결 한도와 거부, `memory`는 내부 임시 테이블,
`innodb`는 버퍼 풀과 Redo 로그, `cache`는 테이블과 스레드 캐시, `durability`는 커밋과 바이너리 로그 동기화 설정을 확인합니다.

Performance Schema의 전역 설정과 상태를 1~60초 간격으로 두 번 조회합니다. 모니터링 트래픽도 포함됩니다.
필수 값 누락, 서버나 대상 설정 변경, 카운터 초기화를 감지하면 진단을 중단합니다.
비율의 분모가 0이면 계산할 수 없다고 표시합니다. 피크 시간에 다시 측정하고 호스트 자원을 확인하세요.
설정을 변경하거나 최적값을 산출하지 않습니다.

<a id="sessions"></a>

### 세션·트랜잭션·잠금

#### `get_active_connections` — 실행 중인 작업

**입력** `database_name`, `user_filter`, `db_filter`

> get_active_connections 도구를 사용해 db_filter=test_ecommerce로 활성 세션을 걸러 연결 ID와 현재 상태 지속 시간을 보여줘.

user_filter와 db_filter는 부분 일치입니다. database_name은 접속할 DB를 지정합니다. SQL은 일부만 표시됩니다.

#### `get_connection_info` — 유휴 연결 확인

**입력** `database_name`

> get_connection_info 도구를 사용해 보이는 클라이언트 연결을 Sleep과 작업 중인 연결로 나눠줘.

시간은 현재 상태가 지속된 기간입니다. Sleep 상태에서도 트랜잭션이 열려 있을 수 있습니다.

#### `get_connection_summary` — 연결 집중도

**입력** `limit=20`

> get_connection_summary 도구를 사용해 사용자·호스트·DB 조합별 연결 수 상위 10개와 유휴 연결 수를 알려줘.

전체 연결 수와 한도는 각 행에 반복됩니다. 그룹별로 더하지 마세요.

#### `get_transactions` — 미종료 트랜잭션

**입력** `limit=20`

> get_transactions 도구를 사용해 가장 오래 열린 InnoDB 트랜잭션 10개의 경과 시간과 잠긴 행·수정한 행 수를 보여줘.

PROCESS 권한이 필요할 수 있습니다. 유휴 트랜잭션은 현재 SQL이 NULL일 수 있습니다.

#### `get_transaction_history` — 트랜잭션 종료 이력

**입력** `thread_id`, `limit=20`

> get_transaction_history 도구를 사용해 최근 종료된 트랜잭션 10개의 결과와 소요 시간, 격리 수준을 알려줘.

events_transactions_history_long 수집이 필요합니다. thread_id로 특정 스레드의 이력을 좁힙니다.

#### `get_lock_monitoring` — 데이터 잠금

**입력** `database_name`

> get_lock_monitoring 도구를 사용해 test_ecommerce 객체의 잠금을 GRANTED와 WAITING으로 나누고 연결 ID를 보여줘.

DB를 생략하면 조회 가능한 전체 스키마를 봅니다. 5.7은 경합 중인 잠금만 표시합니다. 잠금 데이터에 키 값이 포함될 수 있습니다.

#### `get_lock_waits` — 차단·대기 관계

**입력** `limit=20`

> get_lock_waits 도구를 사용해 대기 시간이 긴 10건의 waiting_pid, blocking_pid, 잠긴 테이블과 대기 시간을 보여줘.

sys.innodb_lock_waits 접근이 필요합니다. 차단 세션이 유휴 상태일 수 있고 잠금 해제 후에는 결과가 비어도 정상입니다.

#### `get_metadata_locks` — 메타데이터 잠금

**입력** `limit=20`

> get_metadata_locks 도구를 사용해 대기 중인 메타데이터 잠금을 먼저 보여주고 같은 객체의 잠금 소유자를 정리해줘.

메타데이터 잠금 계측이 필요합니다. 객체 이름이 같다는 사실만으로 차단 관계를 확정할 수 없습니다.

#### `get_ddl_progress` — 테이블 변경 진행률

**입력** `limit=20`

> get_ddl_progress 도구를 사용해 실행 중인 InnoDB ALTER TABLE의 현재 단계와 완료 작업량, 추정 진행률을 보여줘.

events_stages_current와 InnoDB ALTER 계측이 필요합니다. NULL은 추정 불가이며 100%여도 작업 종료를 보장하지 않습니다.

<a id="statements"></a>

### SQL 성능과 실행 이력

#### `get_slow_queries` — SQL 패턴별 순위

**입력** `database_name`, `limit=20`, `sort_by=total`

> get_slow_queries 도구를 사용해 test_ecommerce에서 sort_by=maximum으로 상위 10개 SQL 패턴과 실행 횟수, 평균 시간을 보여줘.

정렬은 total, average, maximum, count 중 선택합니다. 실행 당시 기본 스키마 기준이며 빠른 SQL도 집계됩니다.

#### `get_slow_log` — 기록된 슬로우 쿼리

**입력** `include_sql=false`, `limit=20`

> get_slow_log 도구를 사용해 슬로우 로그 최근 5건의 실행 시간, 잠금 시간, 검사한 행 수를 원문 없이 보여줘.

slow_query_log 활성화, TABLE 출력 및 mysql.slow_log 조회 권한이 필요합니다. 큰 로그의 정렬에는 비용이 듭니다.

#### `get_statement_cpu` — 누적 CPU 사용 시간

**입력** `limit=20`

> get_statement_cpu 도구를 사용해 누적 CPU 시간이 긴 SQL 패턴 10개와 실행 횟수를 보여주고 미수집이면 이유를 알려줘.

MySQL 8.0.28 이상, events_statements_cpu와 SQL 요약 수집이 필요합니다. CPU 시간과 경과 시간은 다릅니다.

#### `get_statement_history` — 개별 SQL 실행 이력

**입력** `thread_id`, `database_name`, `include_sql=false`, `limit=20`

> get_statement_history 도구를 사용해 test_ecommerce의 최근 SQL 10건에서 thread_id, event_id, 소요 시간과 오류를 보여줘.

events_statements_history_long의 statement/sql 이벤트만 표시합니다. 기본 스키마 필터는 선택 사항입니다. 원문은 include_sql=true로 요청합니다.

#### `get_statement_stages` — SQL 단계별 시간

**입력** `thread_id`, `statement_event_id`, `limit=20`

> get_statement_stages 도구를 사용해 최근 완료된 SQL 단계 20개를 thread_id와 statement_event_id 조합별로 묶어 소요 시간을 보여줘.

events_stages_history_long이 필요합니다. 특정 SQL은 실행 이력의 thread_id와 event_id를 각각 thread_id와 statement_event_id로 전달합니다.

#### `get_query_execution_plan` — 실행 중인 SQL의 실행 계획

**입력** `connection_id` (필수)

> 먼저 get_active_connections로 실행 중인 SELECT를 찾아줘. 해당 백엔드 연결 ID를 get_query_execution_plan에 전달해서 실행 계획을 보여줘. 대상이 없으면 중단해줘.

양의 MySQL 연결 ID와 실행 계획을 조회할 수 있는 SQL이 필요합니다. 조회 전에 종료될 수 있으며 다른 세션에는 PROCESS 권한이 필요할 수 있습니다.

#### `get_full_table_scans` — 전체 스캔 징후

**입력** `by_table=false`, `limit=20`

> get_full_table_scans 도구를 사용해 스캔 횟수가 많은 SQL 패턴 10개의 검사 행 수와 실행 횟수를 비교해줘.

by_table=true는 인덱스를 사용하지 않은 조회를 테이블별로 집계합니다. 두 통계를 SQL과 테이블의 일대일 대응으로 해석하지 마세요.

#### `get_statement_errors` — SQL 오류와 경고

**입력** `limit=20`

> get_statement_errors 도구를 사용해 오류 횟수 상위 SQL 패턴 10개의 경고 횟수와 last_seen을 보여줘.

last_seen은 해당 패턴이 마지막으로 관측된 시점입니다. 성공한 실행일 수도 있습니다.

<a id="engine"></a>

### InnoDB·메모리·입출력

#### `get_innodb_status` — 엔진 상태

**입력** 없음

> get_innodb_status 도구를 사용해 InnoDB 대기와 보관된 교착 상태 기록을 요약해줘. SQL 리터럴과 행 데이터는 제외해줘.

PROCESS 권한이 필요할 수 있습니다. 최근 교착 상태도 현재 장애보다 앞선 기록일 수 있습니다.

#### `get_buffer_pool_stats` — 버퍼 풀 페이지 사용량

**입력** `limit=20`

> get_buffer_pool_stats 도구를 사용해 풀별 여유 페이지와 변경 후 미기록 페이지를 비교하고 적중률을 천분율로 알려줘.

단위는 페이지입니다. engine_hit_per_mille을 10으로 나누면 백분율입니다.

#### `get_innodb_metrics` — 엔진 지표 수집 상태

**입력** `limit=20`

> get_innodb_metrics 도구를 사용해 지표를 최대 200개 조회해서 활성화된 Purge, Redo, Checkpoint 관련 값만 요약해줘.

상태와 초기화 시간을 먼저 확인하세요. 비활성 지표에 과거 값이 남아 있을 수 있습니다.

#### `get_memory_usage` — 메모리 할당량

**입력** `by_thread=false`, `limit=20`

> get_memory_usage 도구를 사용해 by_thread=true로 현재 메모리 사용량이 큰 스레드와 이벤트 조합 10개를 보여줘.

기본값은 전체 스레드의 이벤트별 집계입니다. 계측된 할당만 포함되며 각 최고점의 발생 시점이 다를 수 있습니다.

#### `get_table_io_stats` — 테이블별 입출력

**입력** `database_name`, `limit=20`

> get_table_io_stats 도구를 사용해 test_ecommerce의 누적 입출력 대기 시간 상위 테이블 10개의 읽기와 쓰기를 비교해줘.

DB 생략 시 performance_schema를 제외합니다. 읽기에 fetch가, 쓰기에 삽입·수정·삭제가 포함되므로 중복 합산하지 마세요.

#### `get_file_io_stats` — 파일별 입출력

**입력** `limit=20`

> get_file_io_stats 도구를 사용해 누적 대기 시간 상위 파일 10개의 읽기·쓰기 바이트를 비교하고 디렉터리 이름은 가려줘.

MySQL이 계측한 파일 작업입니다. 호스트 디스크 사용률은 별도로 측정해야 합니다.

#### `get_wait_events` — 대기 유형별 누적 통계

**입력** `limit=20`

> get_wait_events 도구를 사용해 누적 대기 시간 상위 유형 10개의 횟수와 최장 단일 대기 시간을 보여줘.

유휴 이벤트는 제외합니다. 합계를 비교하기 전에 계측 범위와 가동 시간을 확인하세요.

#### `get_wait_history` — 개별 대기 이력

**입력** `thread_id`, `limit=20`

> get_wait_history 도구를 사용해 최근 유휴 상태를 제외한 대기 20건의 스레드 ID, 작업과 시간을 보여줘.

events_waits_history_long이 필요합니다. thread_id로 범위를 좁힐 수 있습니다. 짧은 대기로도 버퍼가 빠르게 채워집니다.

<a id="schema"></a>

### 데이터베이스와 객체 정의

#### `get_database_list` — DB 목록

**입력** `database_name`

> get_database_list 도구를 사용해 사용자 DB의 문자 집합, 정렬 규칙과 추정 크기를 보여줘.

시스템 스키마 4개는 제외합니다. database_name은 연결에만 쓰입니다. 통계가 없을 때도 크기가 0으로 표시될 수 있습니다.

#### `get_current_database_info` — 단일 DB 요약

**입력** `database_name`

> get_current_database_info 도구를 사용해 test_ecommerce의 문자 집합과 테이블 수, 엔진 분포를 알려줘.

생략하면 연결 기본 DB를 사용합니다. 합계를 해석하기 전에 DB 이름을 확인하세요.

#### `get_table_list` — 테이블·뷰 목록

**입력** `database_name`, `table_type`

> get_table_list 도구를 사용해 test_ecommerce에서 table_type을 BASE TABLE로 지정하고 엔진과 추정 행 수를 보여줘.

VIEW로 뷰를 조회합니다. DB 생략 시 연결 기본 DB가 있으면 해당 DB를 우선 조회합니다.

#### `get_table_schema_info` — 열과 키 구조

**입력** `table_name` (필수), `database_name`

> get_table_schema_info 도구를 사용해 test_ecommerce.orders의 열과 키를 조회하고 customer_id가 customers와 어떻게 연결되는지 알려줘.

테이블명과 DB명을 분리해 전달합니다. table_name에 빈 문자열을 주면 DB 개요를 조회합니다.

#### `get_table_ddl` — 객체 생성 정의

**입력** `table_name` (필수), `database_name`

> get_table_ddl 도구를 사용해 test_ecommerce.orders의 CREATE TABLE 정의를 조회하고 외래 키를 요약해줘.

SHOW CREATE TABLE을 사용합니다. 뷰는 SHOW VIEW 권한이 필요할 수 있습니다. 공유 전 민감한 내용을 점검하세요.

#### `get_partition_info` — 파티션 구성

**입력** `database_name`, `limit=20`

> get_partition_info 도구를 사용해 조회 가능한 파티션의 방식, 경계와 크기 추정치를 보여줘.

기본 범위는 접근 가능한 전체 스키마입니다. 파티션 테이블만 표시하므로 예제 DB에서 비어 있을 수 있습니다.

#### `get_stored_objects` — 저장 객체 목록

**입력** `database_name`, `include_body=false`, `limit=20`

> get_stored_objects 도구를 사용해 test_ecommerce의 프로시저·함수·트리거·이벤트를 본문 없이 보여줘.

DB를 생략하면 보이는 전체 스키마를 조회합니다. include_body=true는 리터럴을 노출할 수 있습니다. 권한에 따라 목록이 달라집니다.

<a id="storage"></a>

### 공간과 인덱스

#### `get_database_size_info` — DB별 용량 비교

**입력** `database_name`

> get_database_size_info 도구를 사용해 전체 사용자 DB의 데이터와 인덱스 크기 추정치를 비교해줘.

일반 테이블 기준입니다. database_name을 지정하면 한 스키마만 집계합니다.

#### `get_table_size_info` — 대용량 테이블

**입력** `database_name`, `limit=20`

> get_table_size_info 도구를 사용해 test_ecommerce에서 추정 크기 상위 테이블 5개를 데이터와 인덱스로 나눠 보여줘.

DB를 생략하면 연결 기본 DB를 우선 사용합니다. 작은 값은 반올림으로 0이 될 수 있습니다.

#### `get_tablespace_info` — 테이블스페이스 할당량

**입력** `limit=20`

> get_tablespace_info 도구를 사용해 할당량이 큰 InnoDB 테이블스페이스 10개의 파일 크기와 할당 바이트를 비교해줘.

파일 크기와 할당량은 다를 수 있습니다. 어느 값도 호스트의 여유 공간을 나타내지 않습니다.

#### `get_storage_growth` — 크기 변화 측정

**입력** `database_name`, `previous`

> get_storage_growth 도구를 사용해 test_ecommerce를 측정하고 2초 뒤 첫 결과의 snapshot 객체를 previous에 넣어 다시 호출한 다음 바이트 변화량을 알려줘.

동일 서버·DB·권한에서 이전 시점의 값을 사용하세요. 이력을 저장하지 않으며 통계가 캐시될 수 있습니다.

#### `get_index_usage_stats` — 인덱스 사용 통계

**입력** `database_name`, `limit=20`, `include_usage=true`

> get_index_usage_stats 도구를 사용해 test_ecommerce의 인덱스 열 30건을 조회해서 추정 선택도와 실제 조회 횟수를 비교해줘.

각 열에 인덱스 단위 통계가 반복됩니다. include_usage=false는 구조만 조회합니다. 사용량 조회 실패 안내도 확인하세요.

#### `get_unused_indexes` — 조회 기록이 없는 인덱스

**입력** `limit=20`

> get_unused_indexes 도구를 사용해 관측된 조회 횟수가 0인 보조 인덱스 10개를 찾아 삭제 전에 필요한 근거를 설명해줘.

가동 시간, 통계 초기화, 계측 범위, 비정기 작업을 확인하세요. 조회 0건만으로 삭제를 결정할 수 없습니다.

#### `get_redundant_indexes` — 중복 후보 검토

**입력** `limit=20`

> get_redundant_indexes 도구를 사용해 중복 후보와 이를 포함하는 인덱스를 짝지어 열 순서를 비교해줘.

sys.schema_redundant_indexes가 필요합니다. 고유성 및 외래 키 의존성은 따로 점검하세요.

<a id="replication"></a>

### 복제·로그·복구

#### `get_replication_status` — 복제 채널 확인

**입력** 없음

> get_replication_status 도구를 사용해 채널별 수신·적용 스레드 상태와 지연, 마지막 오류를 접속 주소 없이 알려줘.

복제 상태 조회 권한이 필요합니다. 단일 서버는 빈 결과가 가능하며 NULL은 지연 시간 미확인입니다.

#### `get_group_replication_status` — 그룹 구성원 확인

**입력** 없음

> get_group_replication_status 도구를 사용해 Group Replication 구성원과 상태를 조회하고 역할은 실제 반환된 경우만 표시해줘.

replication_group_members 조회 권한이 필요합니다. 빈 결과나 오프라인 상태로 그룹의 정상 작동을 판단할 수 없습니다.

#### `get_gtid_status` — 전역 트랜잭션 ID 확인

**입력** 없음

> get_gtid_status 도구를 사용해 GTID 모드와 일관성 설정을 보여주고 실행 및 제거된 트랜잭션 집합을 요약해줘.

한 서버의 집합만으로 복제본이 원본을 따라잡았는지 판단할 수 없습니다.

#### `get_binary_logs` — 바이너리 로그 보존

**입력** `limit=20`

> get_binary_logs 도구를 사용해 바이너리 로그 활성화와 보존 설정을 확인하고 활성 상태라면 현재 위치와 최신 파일 5개를 보여줘.

비활성 상태면 설정만 표시합니다. 파일·위치 조회에는 REPLICATION CLIENT 등의 권한이 필요하며 조회 사이에 파일이 바뀔 수 있습니다.

#### `get_backup_readiness` — 복구 전제 조건

**입력** 없음

> get_backup_readiness 도구를 사용해 시점 복구 설정을 점검하고 내구성 설정과 별도로 필요한 백업 증거를 구분해줘.

log_bin, sync_binlog, innodb_flush_log_at_trx_commit을 확인하세요. 백업 완료와 복원 테스트는 외부에서 확인해야 합니다.

#### `get_error_log` — 서버 오류 확인

**입력** `include_message=false`, `limit=20`

> get_error_log 도구를 사용해 최근 서버 로그 10건의 우선순위, 코드와 하위 시스템을 메시지 원문 없이 정리해줘.

MySQL 8.0.22 이상과 호환되는 로그 출력 구성이 필요합니다. include_message=true는 민감한 정보를 노출할 수 있습니다.

<a id="accounts"></a>

### 계정과 권한

#### `get_user_list` — 계정 상태 점검

**입력** `database_name`

> get_user_list 도구를 사용해 인증 정보를 노출하지 않고 계정 잠금, 비밀번호 만료와 인증 플러그인 현황을 요약해줘.

mysql.user 접근이 필요합니다. database_name은 연결 DB만 선택합니다. 부여 권한은 별도로 확인하세요.

#### `get_user_privileges` — 부여 권한 조회

**입력** `user`, `host`, `role`, `role_host`

> get_user_privileges 도구를 사용해 MCP가 사용하는 현재 DB 계정의 부여 권한을 적용 범위별로 보여줘.

다른 계정은 user와 host를 함께 지정합니다. MySQL 8 이상에서 role과 role_host를 함께 주면 지정한 역할 하나의 권한을 확장합니다.

#### `get_security_audit` — 계정 위험 요소 검토

**입력** `limit=20`

> get_security_audit 도구를 사용해 잠기지 않은 계정 중 광범위한 정적 권한이나 전체 호스트 허용 설정이 있는 사례와 추가 확인 사항을 알려줘.

mysql.user 접근이 필요합니다. 역할은 확장하지 않습니다. 빈 인증 데이터는 외부 인증 플러그인 때문일 수 있습니다.

<a id="scenarios"></a>

## 운영 시나리오

요청문을 하나씩 복사해 사용하세요. 사용한 도구와 확인하지 못한 근거도 함께 요청하고, 변경 작업은 별도로 검토하세요.

### 종합 건강 점검

> 서버와 계측 상태를 먼저 확인해줘. 연결 한도 사용률, 실행 중인 스레드 수, 현재 행 잠금 대기 수와 5초간 QPS·TPS를 보여줘. 현재값·구간 변화율·누적값을 구분하고 우려되는 항목마다 근거와 다음 확인 사항을 하나씩 적어줘.

### 응답 지연 원인 분석

> test_ecommerce의 응답 지연을 조사해줘. 활성 세션과 차단 관계를 최근 SQL 이력, SQL 패턴별 누적 실행 시간, CPU, 스캔 지표와 파일 대기 통계에 대조해줘. 서버 전체 수치는 따로 표시하고 현재 상황과 과거 누적 기록을 구분해 근거가 강한 원인 후보부터 정리해줘.

### 잠금 대기와 교착 상태

> 현재 InnoDB 대기·차단 세션의 연결 ID를 열린 트랜잭션과 대조해줘. 메타데이터 잠금 대기는 별도로 확인하고 보관된 교착 상태가 있다면 기록 시각으로 이번 현상과 연관성을 검토해줘. 세션을 종료하거나 행 데이터를 노출하지 마.

### 인덱스 검토

> test_ecommerce.orders의 인덱스 정의와 관측된 조회 횟수를 미사용·중복 후보와 대조해줘. 외래 키, 고유성, 가동 시간, 계측 범위를 확인하고 변경 제안 전에 필요한 추가 근거를 정리해줘.

### 복제 장애 진단

> 확인 가능한 모든 복제 채널의 수신·적용 스레드 상태, 지연 시간, 마지막 오류와 GTID 설정을 알려줘. 필요한 경우 그룹 구성원도 확인해줘. 채널을 확인할 수 없는 경우와 측정된 지연이 0인 경우를 구분해줘. 복제를 시작하거나 중단하지 마.

### 계정과 권한 감사

> 계정 상태와 광범위한 정적 권한을 점검해줘. 현재 MCP 계정의 부여 권한을 확인하고 추가로 권한을 펼쳐 봐야 하는 역할을 알려줘. 현재 계정으로 확인할 수 없는 범위를 설명하고 비밀번호·해시·불필요한 계정 식별자는 제외해줘.

### 용량 및 복구 준비 점검

> DB별 추정 크기, 큰 테이블, 테이블스페이스와 바이너리 로그 보존 설정을 비교해줘. 같은 서버와 DB의 이전 스냅샷을 제공했다면 변화량도 계산해줘. 복구 관련 설정과 추가로 필요한 백업 기록, 복원 테스트 결과, 호스트 여유 공간 지표를 구분해줘.

<a id="labs"></a>

## 로컬 실습

**폐기할 수 있는 예제 환경에서만** 진행하세요. SQL은 MCP 밖에서 MySQL 클라이언트로 실행합니다.
저장소 루트에서 세션마다 터미널을 열고 다음 명령을 실행합니다. 예제 root 비밀번호는 터미널 입력창에만 입력합니다.
접속한 DB가 의도한 예제 DB이고 조회할 행이 있는지 확인하세요.

```bash
docker compose exec mysql mysql --protocol=socket --host=localhost -uroot -p test_ecommerce
```

```sql
SELECT VERSION(), DATABASE(), CONNECTION_ID();
SELECT id FROM customers ORDER BY id LIMIT 1;
```

### 슬로우 로그와 CPU 활동 만들기

`get_monitoring_capabilities`로 로그 출력 위치와 기준 시간을 확인합니다.
[예제 설정](configuration.ko.md#mysql-compatibility)에서 MySQL 클라이언트로 다음 SQL을 한 번 실행합니다.

```sql
SELECT BENCHMARK(50000, SHA2('monitoring-test', 256)), SLEEP(1.1);
```

> get_slow_log로 최근 5건을 확인하고 get_statement_history로 test_ecommerce의 SQL 이력을 조회해줘. 측정된 실행 시간과 설정된 1초 기준을 비교해줘. 지원되는 환경이면 get_statement_cpu로 누적 CPU 시간도 확인해줘. SQL 원문은 숨겨줘.

SLEEP은 경과 시간을 늘리고 해시 반복 연산은 CPU를 사용합니다. 새 SQL 패턴이 상위 N개에 들지 않을 수 있습니다.
특정 실행의 단계별 시간은 이력이 덮어써지기 전에 스레드 ID와 이벤트 ID로 확인하세요.

### 잠금 대기 관찰하기

연결 ID가 다른 **MySQL 세션 두 개**를 열어 둡니다. 잠금을 해제할 때까지 다른 작업이 대기할 수 있습니다.

**세션 A**에서 잠금을 획득합니다. 행이 반환된 뒤 다음 단계로 넘어갑니다.

```sql
START TRANSACTION;
SELECT id FROM customers ORDER BY id LIMIT 1 FOR UPDATE;
```

**세션 B**에서 같은 잠금을 요청하고 대기 상태로 둡니다.

```sql
START TRANSACTION;
SELECT id FROM customers ORDER BY id LIMIT 1 FOR UPDATE;
```

**세션 B가 대기하는 동안 MCP 채팅창**에 다음 요청문을 입력합니다.

> get_lock_waits로 test_ecommerce.customers의 blocking_pid와 waiting_pid를 보여줘. get_transactions와 test_ecommerce 대상 get_lock_monitoring 결과를 대조하고 확인하지 못한 정보도 알려줘.

A가 차단 세션, B가 대기 세션으로 표시되어야 합니다. 한쪽만 기다리는 상황이므로 교착 상태는 예상하지 않습니다.
B의 대기 시간이 초과되면 조회 전에 차단 관계가 사라질 수 있습니다.

**실습이 실패해도 잠금을 해제하세요.** 먼저 A에서 다음 명령을 실행합니다.
B의 명령이 끝나거나 대기 시간이 초과되면 B에서도 같은 명령을 실행합니다.

```sql
ROLLBACK;
```

잠금 대기 조회를 반복해 해당 세션 쌍이 사라졌는지 확인합니다. 두 클라이언트에서 각각 `exit`로 종료합니다.

<a id="results"></a>

## 결과 판독

| 관측 결과 | 확인할 사항 |
| --- | --- |
| 호출 누락 또는 다른 도구 사용 | 클라이언트의 호출 기록, 활성화한 연결과 등록 이름을 확인하고 단일 도구 요청문으로 다시 시도합니다. |
| 빈 결과 | 범위·권한·계측 상태를 확인합니다. 단일 서버, 이미 풀린 잠금, 덮어쓴 이력 때문에 결과가 없을 수 있습니다. |
| 비활성 또는 미지원 | [버전별 요건](configuration.ko.md#mysql-compatibility), 수집·계측 항목, 로그 출력 위치를 확인합니다. 미수집으로 기록합니다. |
| 접근 거부 | 계정, 선택한 DB와 [필요한 권한](configuration.ko.md#최소-권한-계정)을 확인합니다. 과도한 권한 부여는 피합니다. |
| 결과 잘림 | 지원하는 범위 필터를 사용하거나 해당 도구의 허용 범위 안에서 limit을 높입니다. |
| SQL 오류 또는 수치 불일치 | 민감한 값을 제거한 오류, 버전, 도구 이름과 인수를 기록합니다. 부분 결과로 결론을 내리지 않습니다. |
