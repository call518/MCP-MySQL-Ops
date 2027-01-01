# MySQL 운영 및 모니터링 MCP 서버

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Docker Pulls](https://img.shields.io/docker/pulls/call518/mcp-server-mysql-ops)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat&logo=mysql&logoColor=white)
[![BuyMeACoffee](https://raw.githubusercontent.com/pachadotdev/buymeacoffee-badges/main/bmc-donate-yellow.svg)](https://www.buymeacoffee.com/call518)

[![Deploy to PyPI with tag](https://github.com/call518/MCP-MySQL-Ops/actions/workflows/pypi-publish.yml/badge.svg)](https://github.com/call518/MCP-MySQL-Ops/actions/workflows/pypi-publish.yml)
![PyPI](https://img.shields.io/pypi/v/MCP-MySQL-Ops?label=pypi%20package)
![PyPI - Downloads](https://img.shields.io/pypi/dm/MCP-MySQL-Ops)

---

[English](README.md)

## MCP-MySQL-Ops란?

MCP-MySQL-Ops는 Claude Desktop, OpenWebUI 등 Model Context Protocol(MCP, 모델 컨텍스트 프로토콜)
클라이언트에서 자연어로 MySQL 서버를 조회할 수 있게 합니다. 서버 상태, 연결, 스키마, 테이블 크기,
인덱스, 잠금과 Performance Schema(성능 스키마) 데이터를 읽습니다.

요청 예시입니다.

```text
MySQL 서버 버전과 가동 시간을 알려줘.
활성 연결 목록을 보여줘.
전체 데이터베이스에서 가장 큰 테이블을 찾아줘.
최근 슬로우 쿼리의 패턴을 보여줘.
잠금 대기와 인덱스 사용 현황을 확인해줘.
```

[분야별 요청 예시](docs/usage-guide.ko.md#example-queries-by-area) ·
[전체 도구 55개](docs/usage-guide.ko.md#tools) ·
[운영 시나리오](docs/usage-guide.ko.md#scenarios) ·
[슬로우 쿼리와 잠금 대기](docs/usage-guide.ko.md#labs) ·
[결과 판독](docs/usage-guide.ko.md#results)

## 빠른 시작

MCP-MySQL-Ops를 실행하는 컴퓨터에서 접근할 수 있는 MySQL 서버와 계정이 필요합니다.
아래 방법 중 하나를 선택하세요. Claude Desktop에서 MCPB를 설치하는 방법이 가장 빠릅니다.
터미널에서 사용하려면 [Claude Code CLI](#claude-code-cli)를 참고하세요.
Docker Compose는 MCP 서버, OpenWebUI, 선택 사항인 MCPO 호환 프록시, 예제 MySQL 데이터베이스를 실행합니다.
Claude Desktop과 OpenWebUI의 연결 경로는 [흐름도](#flow-diagram-of-quickstarttutorial)를 참고하세요.

세 방법 모두 등록된 MySQL 도구는 읽기 전용입니다.

<a id="claude-desktop-integration"></a>

### 방법 A. Claude Desktop에서 MCPB 설치(가장 빠른 방법)

1. 최신 [GitHub Release](https://github.com/call518/MCP-MySQL-Ops/releases)에서 `mcp-mysql-ops-<version>.mcpb`를 내려받습니다.
2. **Settings → Extensions → Advanced settings → Install Extension…**을 열고 파일을 선택합니다.
3. MySQL 연결 설정을 입력합니다. 호스트와 비밀번호는 필수이며, 포트·사용자·기본 데이터베이스는 미리 채워진 값에서 변경할 수 있습니다.
4. `MySQL 서버 버전과 가동 시간을 알려줘.`라고 요청합니다.

Claude Desktop을 실행하는 컴퓨터에서 MySQL 서버에 접속할 수 있어야 합니다.
`uvx`, 소스 실행, 문제 해결은 [Claude Desktop 안내](docs/claude-desktop-guide.ko.md)를 참고하세요.

<a id="option-b-openwebui-with-docker-compose"></a>

### 방법 B. OpenWebUI와 Docker Compose 사용

Git, Compose 플러그인을 포함한 Docker, 도구 호출을 지원하는 모델 제공자가 필요합니다.

**1. 설정 준비**

```bash
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 mcp-config.json.http.local
openssl rand -hex 32   # use the output as WEBUI_SECRET_KEY
vi .env                # set WEBUI_SECRET_KEY and review the MYSQL_* values
```

기본 스택은 내장 MySQL 예제 데이터베이스를 사용합니다. 기존 서버를 사용하려면 `MYSQL_*` 값을
설정하고 [기존 데이터베이스 연결 안내](docs/openwebui-guide.ko.md#use-an-existing-mysql-server)를 따르세요.

**2. 스택 시작**

```bash
docker compose up -d
docker compose ps      # wait until mcp-server is healthy
```

OpenWebUI(`http://localhost:3004`), MCP 서버(`http://localhost:18004/mcp`),
MCPO(`http://localhost:8004`), 예제 MySQL 데이터베이스(`127.0.0.1:13306`)가 시작됩니다.
공개 포트는 기본적으로 `127.0.0.1`에 바인딩됩니다.

**3. 모델 제공자 연결**

아래 절차는 MCP 직접 연결과 MCPO 연결에 공통으로 적용됩니다.

1. `http://localhost:3004`를 열고 관리자 계정을 만듭니다.
2. **Settings → Admin → Connections**에서 OpenAI 연결을 추가합니다. URL은
   `https://api.openai.com/v1`, **Auth**는 `Bearer`와 OpenAI API 키, **API Type**은
   **Chat Completions**로 설정하고 저장합니다. 다른 제공자는
   [OpenWebUI 설정 안내](docs/openwebui-guide.ko.md#3-openwebui-013-설정)를 참고하세요.
3. 빠른 시작에서는 모델의 추론을 끈 상태로 Chat Completions에서 도구를 호출합니다.
   `.env.example`에 다음 기본값이 있습니다.

   ```dotenv
   DEFAULT_MODEL_PARAMS={"reasoning_effort":"none"}
   ```

   이 값은 모든 모델에 적용되며 **API Type**은 **Chat Completions**여야 합니다.
   OpenWebUI 0.13은 **Responses**에서도 `reasoning_effort`를 전송하므로 모든 요청이
   `Unsupported parameter: 'reasoning_effort'` 오류로 실패합니다.
   `open-webui-data-mcp-mysql-ops` 볼륨이 이미 있으면 저장된 값이 우선합니다.
   **Settings → Admin → Models → Model Defaults → Model Parameters**에서도 같은 값을 지정하세요.
   **Responses**에서 모델 추론을 유지하려면 [추론 모델 호환성](docs/openwebui-guide.ko.md#reasoning-model-compatibility)을 참고하세요.

**4. MCP 서버 연결**

1. **Settings → Admin → Tools → Integrations → External Tool Servers**에서
   `MCP (Streamable HTTP)` 타입을 추가합니다. URL은 `http://mcp-server:8000/mcp`,
   인증은 `None`으로 지정합니다.
2. **Settings → Admin → System → Interface → Chat**에서 **Tool Search**와
   **Defer Built-in Tools**를 켭니다. 모델의 한도 안에서 전체 도구를 사용할 수 있도록
   **Deferral Threshold**를 `0`으로 설정합니다.
3. 새 대화의 **Integrations → Tools**에서 연결을 활성화하고
   `mcp-mysql-ops로 MySQL 서버 버전과 가동 시간을 알려줘.`라고 요청합니다.

> **MCPO는 선택 사항입니다.** MCP 도구를 OpenAPI REST 서버로 제공하는 프록시입니다.
> 위의 직접 연결 구성에서는 다음 서비스만 실행할 수 있습니다.
>
> ```bash
> docker compose up -d mysql mysql-init-data mcp-server open-webui
> ```

[OpenWebUI 안내](docs/openwebui-guide.ko.md)에서 MCP 직접 연결, MCPO, Bearer 인증, 모델 설정,
기존 MySQL 서버 연결 및 문제 해결을 확인할 수 있습니다.

<a id="claude-code-cli"></a>

### 방법 C. Claude Code CLI

Claude Code를 실행하는 컴퓨터의 `PATH`에서 `claude`와 `uvx`를 사용할 수 있어야 합니다.
아래 예시 값을 MySQL 서버와 읽기 전용 계정에 맞게 바꾸고, 프로젝트 외부의
`~/.mcp-mysql-ops.env`에 저장하세요.

```dotenv
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=mysql_reader
MYSQL_PASSWORD='replace-with-your-password'
MYSQL_DATABASE=app_db
```

Claude Code를 사용할 프로젝트 디렉터리에서 Bash 또는 Zsh로 아래 명령을 실행하세요.
`--scope local`로 등록하면 해당 프로젝트에서 본인만 사용할 수 있습니다.
Claude Code는 PyPI 패키지를 로컬에서 실행하고 stdio(표준 입출력)로 연결합니다.

```bash
claude mcp add \
  --scope local \
  --transport stdio \
  mcp-mysql-ops -- \
  uvx --python 3.12 \
    --env-file "$HOME/.mcp-mysql-ops.env" \
    mcp-mysql-ops --type stdio
```

같은 디렉터리에서 `claude`를 실행한 뒤 `/mcp`에서 `mcp-mysql-ops`가 연결됐는지 확인하세요.
`mcp-mysql-ops로 MySQL 서버 버전과 가동 시간을 알려줘.`라고 요청합니다.

[Claude Code MCP 공식 문서](https://code.claude.com/docs/en/mcp) ·
[uvx 명령어 참고 문서](https://docs.astral.sh/uv/reference/cli/#uvx)

### 기타 설치 및 운영 안내

| 안내 | 내용 |
| --- | --- |
| [사용법](docs/usage-guide.ko.md) | [분야별 요청 예시](docs/usage-guide.ko.md#example-queries-by-area) |
| [설정](docs/configuration.ko.md) | MySQL 연결, 전송 방식, 인증, 로컬 파일 |
| [Claude Desktop](docs/claude-desktop-guide.ko.md) | MCPB, `uvx`, 소스, Docker 브리지, 원격 커넥터 |
| [OpenWebUI](docs/openwebui-guide.ko.md) | MCP 직접 연결, MCPO, 추론 모델, 문제 해결 |
| [개발](docs/development.ko.md) | 테스트, MCPB 빌드, 릴리스 검증 |

## 아키텍처와 내부 구조

[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue)](https://deepwiki.com/call518/MCP-MySQL-Ops)

---

## 개요

이 소스에는 **읽기 전용 도구 55개**가 등록되어 있습니다. 게시된 릴리스 버전에 따라 도구 목록이 다를 수 있습니다.

## 기능

- ✅ **버전 감지**. 지원 대상 MySQL 버전을 식별합니다.
- ✅ **자연어 요청**. 슬로우 쿼리 조회나 테이블 크기 분석을 요청할 수 있습니다.
- ✅ **읽기 전용 세션**. 도구별로 필요한 접근 권한을 확인합니다.
- ✅ **Performance Schema 연동**. MySQL 내장 계측으로 쿼리를 분석합니다.
- ✅ **데이터베이스 모니터링**. 스토리지 엔진과 연결, 성능을 관찰합니다.
- ✅ **쿼리 분석**. Performance Schema 통계로 성능을 파악합니다.
- ✅ **스키마와 구조 조회**. 테이블과 인덱스의 상세 정보를 확인합니다.
- ✅ **스토리지 엔진 분석**. InnoDB 상태와 테이블 최적화에 참고할 정보를 확인합니다.
- ✅ **여러 데이터베이스 조회**. 같은 서버에서 여러 데이터베이스를 비교하고 모니터링합니다.
- ✅ **복제 모니터링**. 접근 가능한 채널을 조회합니다.
- ✅ **도구 확장**. 소스를 수정하거나 도구를 추가할 수 있습니다.

### 🔧 상세 기능

- Performance Schema 기반 쿼리 모니터링과 분석
- 현재 연결과 프로세스 모니터링
- 스토리지 엔진 상태와 최적화 분석
- 데이터베이스 용량과 테이블 크기 분석
- 인덱스 사용 현황과 중복 후보 분석

## 도구 사용 화면

---

![MCP-MySQL-Ops 도구 사용 화면](img/screenshot-000.png)

---

![MCP-MySQL-Ops 도구 사용 화면](img/screenshot-001.png)

---

## Docker Compose 튜토리얼

> `docker-compose.yml`의 `mysql` 컨테이너는 빠른 시작용입니다. 환경 변수를 바꿔 기존 MySQL 서버에 연결할 수 있습니다.

> **기존 MySQL 서버를 연결하는 경우**
> - `.env`의 `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`를 대상 서버에 맞춥니다.
> - `mysql`과 `mysql-init-data` 서비스가 없는 `docker-compose.custom-db.yml`을 사용합니다.

<a id="flow-diagram-of-quickstarttutorial"></a>

### 빠른 시작과 튜토리얼 흐름도

![MCP 클라이언트가 MCP-MySQL-Ops를 통해 MySQL에 연결하는 경로와 선택 사항인 MCPO 프록시](img/MCP-Workflow-of-Quickstart-Tutorial.png)

Claude Desktop은 MCPB에서 stdio를 사용합니다. 이 튜토리얼의 OpenWebUI는 Streamable HTTP로
직접 연결합니다. 점선은 선택 사항인 MCPO 경로입니다. 그림에 표시된 별도의 SSE 전송 방식은 지원하지 않습니다.

### 1. 환경 설정

> 예제 초기화 스크립트는 설정한 계정에 예제 데이터베이스 4개의 권한을 부여합니다.
> 기존 서버에는 [최소 권한 계정](docs/configuration.ko.md#최소-권한-계정)을 준비하세요.

```bash
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops

# Prepare the local settings and MCPO configuration
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 mcp-config.json.http.local
openssl rand -hex 32   # use the output as WEBUI_SECRET_KEY
vi .env
```

**예제 스택의 기본 설정**

```bash
#### MySQL Root Configuration for Docker:
MYSQL_ROOT_HOST=%
MYSQL_ROOT_PASSWORD=changeme

#### MySQL Host Configuration:
MYSQL_HOST=host.docker.internal
MYSQL_PORT=13306
MYSQL_USER=root
MYSQL_PASSWORD=${MYSQL_ROOT_PASSWORD}
MYSQL_DATABASE=test_ecommerce
```

**기존 MySQL 서버를 연결하는 설정**

```bash
# Edit .env file with your MySQL connection details
MYSQL_HOST=your-mysql-server.com
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_default_db

# Start the stack without the built-in MySQL services
docker compose -f docker-compose.custom-db.yml up -d
```

> MySQL 컨테이너는 초기 데이터베이스를 설정하고 볼륨에 데이터를 보존합니다.

MCPO 프록시의 API 문서는 http://localhost:8004/mcp-mysql-ops/docs 에서 확인할 수 있습니다.

### 2. Docker 스택 실행

```bash
# Start all services (MySQL + MCP server + test interfaces)
docker compose up -d

# Check container status
docker compose ps

# Watch the logs (Ctrl+C to exit)
docker compose logs -f mysql-init-data
```

**컨테이너 시작 순서**

- **MySQL과 MCP 서버**는 각각 시작됩니다.
- **MySQL Init Data**는 MySQL 상태 검사를 통과한 뒤 시작합니다.
- **OpenWebUI**는 데이터 초기화가 성공한 뒤 시작합니다.
- **MCPO**는 MCP 서버의 상태 검사를 통과한 뒤 시작합니다.

웹 인터페이스에 접속하기 전에 초기화에 2~3분 정도 기다리고, 다음 명령으로 상태를 확인하세요.

```bash
# Monitor all container logs
docker compose logs -f

# Check service status and confirm mysql-init-data exited with code 0
docker compose ps
```

### 3. 테스트 데이터 자동 생성

최초 기동 시 `mysql-init-data` 컨테이너가 테스트 데이터를 자동으로 생성합니다.

- `test_ecommerce`, `test_analytics`, `test_inventory`, `test_hr` 등 데이터베이스 4개를 생성합니다.
- 외래 키 관계가 있는 예제 행을 약 5,005개 생성합니다.
- `.env`에서 지정한 `MYSQL_USER`에 예제 데이터베이스의 권한을 부여합니다.
- 접근 범위를 테스트할 수 있도록 예제 계정과 권한을 설정합니다.

**필요할 때 수동 실행**. 예제 데이터베이스 4개가 이미 있으면 초기화를 건너뜁니다.
일부만 있으면 SQL 스크립트가 기존 예제 데이터베이스를 삭제하고 다시 만듭니다.
데이터를 폐기해도 되는 튜토리얼 환경에서만 실행하세요.

```bash
# Run the same initialization command as the Compose service
docker compose run --rm mysql-init-data

# Check generation logs
docker logs mcp-mysql-ops-mysql-init-data
```

**데이터베이스 확인**

```bash
# Connect and verify test databases exist
docker compose exec mysql mysql -u root -p -e "SHOW DATABASES;"
```

### 4. OpenWebUI 접속

웹 인터페이스는 http://localhost:3004/ 에 있습니다.

> `docker compose up -d` 실행 후 2~3분 정도 기다리세요. 초기화가 성공적으로 끝났고,
> MCP 서버의 상태가 `healthy`이며 OpenWebUI가 실행 중인지 아래 명령으로 확인합니다.

```bash
# Verify all containers are running
docker compose ps

# If any container shows "starting" or "unhealthy", wait a bit longer
# You can watch the startup logs:
docker compose logs -f
```

### 5. OpenWebUI에서 도구 등록

이 절차는 Compose에 지정된 OpenWebUI **v0.13.3** 기준입니다.

1. 관리자 계정으로 로그인하고 **Settings → Admin → Connections**에서 모델 제공자를 설정합니다.
   OpenAI의 URL은 `https://api.openai.com/v1`, **Auth**는 `Bearer`와 OpenAI API 키,
   **API Type**은 **Chat Completions**입니다. [빠른 시작](#option-b-openwebui-with-docker-compose)을 참고하세요.
2. **Settings → Admin → Tools → Integrations → External Tool Servers**에서
   `MCP (Streamable HTTP)` 타입과 `http://mcp-server:8000/mcp` URL로 추가합니다.
3. **Settings → Admin → System → Interface → Chat**에서 **Tool Search**, **Defer Built-in Tools**를 켜고 **Deferral Threshold**를 `0`으로 설정합니다.
4. 새 대화의 **Integrations → Tools**에서 연결을 활성화합니다.

OpenAPI 연결이 필요한 경우에만 `http://mcpo-proxy:8000/mcp-mysql-ops`를 사용합니다.
두 연결 방법은 [OpenWebUI 안내](docs/openwebui-guide.ko.md)를 참고하세요.

### 6. 연결 확인

연결을 활성화한 대화에서 자연어로 데이터베이스를 조회합니다.

#### 🚀 요청 예시

- 현재 활성 연결을 보여줘.
- 현재 서버 상태와 설정을 알려줘.
- 테이블 크기와 저장 공간 사용을 분석해줘.
- 데이터베이스별 크기를 보여줘.
- 행 수가 가장 많은 테이블은 뭐야?

---

## 보안과 인증

### Bearer 토큰 인증

`streamable-http` 모드에서 Bearer 토큰으로 원격 접근을 인증할 수 있습니다.
운영 환경에서 HTTP로 연결할 때 이 설정을 사용하세요.

#### 인증 설정

**환경 변수로 활성화**

```bash
# In .env file
REMOTE_AUTH_ENABLE=true
REMOTE_SECRET_KEY=your-secure-secret-key-here
```

**또는 명령행 옵션으로 활성화**

```bash
python -m mcp_mysql_ops --type streamable-http --auth-enable --secret-key your-secure-secret-key-here
```

#### 연결 모드별 인증

1. **stdio 모드(기본값)**. 로컬 프로세스에서 표준 입출력으로 연결하며 토큰이 필요하지 않습니다.
2. **`streamable-http` + `REMOTE_AUTH_ENABLE=false`**. 토큰 없이 연결합니다. 격리된 로컬 환경에서 사용하세요.
3. **`streamable-http` + `REMOTE_AUTH_ENABLE=true`**. Bearer 토큰으로 연결합니다. 운영 환경에서는 이 설정을 사용하세요.

#### 클라이언트 설정

인증을 활성화하면 MCP 클라이언트가 `Authorization` 헤더에 Bearer 토큰을 보내야 합니다.

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "type": "streamable-http",
      "url": "http://your-server:8000/mcp",
      "headers": {
        "Authorization": "Bearer your-secure-secret-key-here"
      }
    }
  }
}
```

#### 운영 환경의 보안 설정

- 운영 환경의 `streamable-http` 연결에는 인증을 활성화합니다.
- 32자 이상의 무작위 비밀 키를 사용합니다.
- 리버스 프록시에 TLS를 구성하여 HTTPS로 연결합니다.
- 방화벽이나 네트워크 정책으로 접근을 제한합니다.
- 비밀 키를 정기적으로 교체합니다.
- 접근 로그에서 허가되지 않은 접근 시도를 확인합니다.

#### 인증 오류

토큰이 없거나 유효하지 않으면 `401 Unauthorized`와 JSON 오류 메시지를 반환합니다.

---

## 🐛 사용법과 설정

전송 방식은 **stdio**와 **Streamable HTTP(`streamable-http`)** 중에 선택합니다.
Streamable HTTP는 Docker 없이도 실행할 수 있으며 상태를 보존하지 않습니다.
세션 관련 제약은 [전송 방식 설정](docs/configuration.ko.md#전송-방식)을 참고하세요.
설정은 명령행 옵션, 환경 변수, 기본값 순으로 적용됩니다.

### 명령행 옵션

- `--type`은 `stdio` 또는 `streamable-http`를 선택합니다. 기본값은 `stdio`입니다.
- `--host`는 HTTP 바인딩 주소를 설정합니다. 기본값은 `127.0.0.1`입니다.
- `--port`는 HTTP 포트를 설정합니다. 기본값은 `8000`입니다.
- `--auth-enable`과 `--auth-disable`은 HTTP Bearer 토큰 인증을 켜거나 끕니다. 생략하면 `REMOTE_AUTH_ENABLE` 값이 적용됩니다.
- `--secret-key`는 Bearer 토큰에 사용할 비밀 키입니다. HTTP 인증을 켤 때 필요합니다.
- `--log-level`은 DEBUG, INFO, WARNING, ERROR, CRITICAL 중에서 로그 수준을 지정합니다. 기본값은 `INFO`입니다.

### 환경 변수

| 변수 | 설명 | 기본값 | 예제 설정 |
| --- | --- | --- | --- |
| `DEFAULT_MODEL_PARAMS` | OpenWebUI 최초 시작 시 기본 모델 매개변수에 반영하는 JSON | - | `{"reasoning_effort":"none"}` |
| `WEBUI_SECRET_KEY` | OpenWebUI에서 계속 사용하는 암호화 및 세션 키 | - | 교체해야 하는 자리표시자 |
| `MCPO_CONFIG_FILE` | MCPO에 마운트하는 Git 추적 제외 로컬 설정 | - | `mcp-config.json.http.local` |
| `PYTHONPATH` | MCP 서버를 가져올 때 사용하는 Python 모듈 검색 경로 | - | `/app/src` |
| `MCP_LOG_LEVEL` | 로그 수준(DEBUG, INFO, WARNING, ERROR, CRITICAL) | `INFO` | `INFO` |
| `FASTMCP_TYPE` | MCP 전송 방식 | `stdio` | `streamable-http` |
| `FASTMCP_HOST` | HTTP 바인딩 주소(`0.0.0.0`은 모든 인터페이스) | `127.0.0.1` | `0.0.0.0` |
| `FASTMCP_PORT` | MCP HTTP 포트 | `8000` | `8000` |
| `REMOTE_AUTH_ENABLE` | HTTP Bearer 인증 활성화. 미지정 또는 빈 값은 `false`. true/false, 1/0, yes/no, on/off 허용(대소문자 무시) | `false` | `false` |
| `REMOTE_SECRET_KEY` | Bearer 토큰에 쓸 비밀 키. HTTP 인증을 켠 상태에서 키가 비어 있으면 서버 시작 중단. 32자 이상 무작위 문자열 권장 | 빈 문자열 | 빈 문자열 |
| `MYSQL_HOST` | MySQL 호스트 이름 또는 IP 주소 | `localhost` | `host.docker.internal` |
| `MYSQL_PORT` | MySQL 포트 | `3306` | `13306` |
| `MYSQL_USER` | MySQL 사용자 | `root` | `root` |
| `MYSQL_PASSWORD` | MySQL 비밀번호 | 빈 문자열 | `changeme` |
| `MYSQL_DATABASE` | MySQL 기본 데이터베이스 | `mysql` | `test_ecommerce` |
| `DOCKER_EXTERNAL_PORT_OPENWEBUI` | OpenWebUI에 매핑하는 호스트 포트 | - | `3004` |

### 환경 변수 준비

저장소에서 `.env.example`을 `.env`로 복사하고 환경에 맞게 설정합니다.

```bash
cp .env.example .env
# Edit .env file with your specific configuration
```

#### 인증 환경 변수의 기본값

- `REMOTE_AUTH_ENABLE`을 지정하지 않거나 주석 처리하거나 빈 값으로 두면 `false`입니다.
- `REMOTE_SECRET_KEY`를 지정하지 않거나 주석 처리하거나 빈 값으로 두면 빈 문자열입니다.
- 인증을 사용하려면 `REMOTE_AUTH_ENABLE`을 `true`, `1`, `yes`, `on` 중 하나로 설정하고 비밀 키를 지정합니다.
- 인증을 켰는데 키가 비어 있으면 HTTP 서버가 시작되지 않습니다. 인증을 끄면 HTTP 요청에 토큰이 필요하지 않습니다.

```bash
# Authentication disabled (all equivalent)
# REMOTE_AUTH_ENABLE=            # undefined/commented
REMOTE_AUTH_ENABLE=false         # explicit false
REMOTE_AUTH_ENABLE=""           # empty string

# Authentication enabled (requires both)
REMOTE_AUTH_ENABLE=true         # or 1, yes, on
REMOTE_SECRET_KEY="<RANDOM_SECRET>"
```

---

## 🛠️ 로컬 개발과 설치

소스에서 MCP 서버를 실행하거나 다른 프로젝트에 통합할 때 아래 두 방법 중 하나를 선택합니다.

### 방법 1. 콘솔 스크립트 사용(권장)

```bash
# Clone and install
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops
pip install -e .

# Run with simple command
mcp-mysql-ops --type stdio
mcp-mysql-ops --type streamable-http --host 127.0.0.1 --port 8000
```

### 방법 2. Python 모듈 실행

```bash
# Clone and set PYTHONPATH
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops
export PYTHONPATH=$(pwd)/src

# Run as module
python -m mcp_mysql_ops --type stdio
python -m mcp_mysql_ops --type streamable-http --host 127.0.0.1 --port 8000
```

콘솔 스크립트는 다른 도구에 연결하기에 편리합니다. 모듈 실행은 소스를 직접 수정하면서 확인할 때 사용할 수 있습니다.

### 테스트 실행

Git 저장소에서 실행합니다. pytest는 `tests/`에서 테스트를 자동 탐색하며, CI의 두 작업은
같은 테스트를 탐색한 뒤 단위·통합 마커로 구분합니다. 단위 테스트는 전송 방식과
Markdown 내부 링크를 검사합니다. 통합 테스트는 MySQL 5.7, 8.0, 8.4를 직접 연결과 ProxySQL 경유로 확인합니다.

```bash
# Install development dependencies once
uv sync --extra dev

# All tests, including Docker integration tests
uv run pytest -ra

# Unit tests only, without Docker
uv run pytest -m "not integration" -ra

# Integration tests only
uv run pytest -m integration -ra

# Select one MySQL version
uv run pytest -m integration -k MySQL8.0 -ra
```

pytest는 필요할 때 테스트 스택을 시작하고 제거합니다. 이미 실행 중인 스택을 사용할 때는
`-ra` 요약에서 건너뛴 서비스를 확인하세요. GitHub Actions에서 MySQL이나 ProxySQL에
접근할 수 없으면 해당 검사가 실패합니다. [로컬 검사 안내](docs/development.ko.md#local-checks)를 참고하세요.

> 통합 테스트에는 실행 중인 Docker가 필요합니다. 테스트 스택은 `127.0.0.1`의
> `3357`(MySQL 5.7), `3380`(8.0), `3384`(8.4)와 ProxySQL용 `6357`, `6380`, `6384`를 사용합니다.
> 반복 실행 시 테스트 환경을 미리 시작해 재사용할 수 있습니다.
>
> ```bash
> docker compose -f tests/docker/docker-compose.test.yml -f tests/docker/docker-compose.proxysql.yml up -d --wait
> uv run pytest -v   # reuses running containers, does not tear down
> ```

#### 지속적 통합(CI)

`main`에 push하거나 pull request를 열면 [테스트 워크플로](.github/workflows/test.yml)가
GitHub 호스팅 러너에서 단위 테스트와 MySQL 5.7, 8.0, 8.4 통합 테스트를 실행합니다.

---

## 예제 테스트 데이터 개요

PostgreSQL MCP 프로젝트와 같은 방식으로, 전용 `mysql-init-data` 컨테이너가 처음 시작할 때 예제 데이터베이스를 생성합니다.

### 🚀 테스트 데이터 자동 생성

`docker-compose.yml`의 `mysql-init-data` 서비스는 `scripts/create-test-data.sh`와
`scripts/create-test-data.sql`을 실행하여 MCP 도구를 시험할 업무 예제 데이터를 생성합니다.

| 데이터베이스 | 용도 | 테이블 | 규모 |
| --- | --- | --- | --- |
| **test_ecommerce** | 전자상거래 | categories, products, customers, orders, order_items | 분류 10, 상품 500, 고객 100, 주문 1,000, 주문 항목 2,500 |
| **test_analytics** | 분석 및 보고 | page_views, sales_summary | 페이지 조회 500, 판매 집계 30 |
| **test_inventory** | 창고 관리 | suppliers, inventory_items, purchase_orders | 공급업체 10, 재고 항목 100, 발주서 50 |
| **test_hr** | 인사 관리 | departments, employees, payroll | 부서 5, 직원 50, 급여 기록 150 |

**전체 규모**는 데이터베이스 4개에 약 5,005행입니다.

**테스트 계정**은 `app_readonly`, `app_readwrite`, `analytics_user`, `backup_user`입니다.

**권한 설정**. 초기화 스크립트는 `.env`의 `MYSQL_USER`가 없으면 만들고, 예제 데이터베이스 4개에 모든 권한을 부여합니다.

**테스트 항목**

- 외래 키 관계와 참조 무결성
- InnoDB 테이블
- 인덱스 사용 현황을 확인할 수 있는 여러 인덱스
- 분석용 시계열 데이터
- 여러 업무 영역의 예제
- 접근 범위가 다른 테스트 계정

### 📋 PostgreSQL 프로젝트와 같은 초기화 방식

[MCP-PostgreSQL-Ops](https://github.com/call518/MCP-PostgreSQL-Ops)와 마찬가지로 아래 구성을 사용합니다.

- 예제 데이터를 생성하는 전용 `mysql-init-data` 컨테이너
- MySQL 상태 검사 이후에 실행되는 의존성
- root 계정으로 데이터베이스를 생성한 뒤 지정 계정에 권한 부여
- 초기화 로그와 오류 보고

---

<a id="tool-compatibility-matrix"></a>

## 도구 호환성 표

대상 버전은 MySQL 5.7.9 이상과 8.0 이상입니다.
[검증 결과](docs/configuration.ko.md#mysql-compatibility)는 5.7.44, 8.0.46, 8.4.11에서
기존 도구 54개를 직접 연결과 ProxySQL 경유로 확인한 결과입니다.
추가된 `get_configuration_advisor`도 5.7, 8.0, 8.4에서 두 연결 방식으로 검증했습니다.
5.7의 SQL 실행별 CPU 및 오류 로그 도구는 필요한 버전을 안내합니다.
연결 도구는 각 계열에서 5.7.39 또는 8.0.22 이전이면 Information Schema(정보 스키마)를 사용합니다.
도구 사용 가능 여부는 권한, 설치 구성 요소, 계측 설정에 따라 달라집니다.
데이터베이스 요약 및 여러 데이터베이스를 조회하는 보조 함수 3개는 내부용입니다.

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
| `get_table_ddl`, `get_partition_info`, `get_stored_objects` | 테이블·뷰 정의, 파티션, 저장 객체. `include_body`로 조회 가능한 SQL 본문 포함 |
| `get_database_size_info`, `get_table_size_info`, `get_tablespace_info`, `get_storage_growth` | DB·테이블 크기 추정치, 테이블스페이스 할당량, 동일 서버·DB의 이전 snapshot 대비 변화 |
| `get_index_usage_stats`, `get_unused_indexes`, `get_redundant_indexes` | 고유 값 수 추정치, 열마다 반복 표시되는 인덱스 단위 조회 횟수, 조회 기록이 없거나 중복되는 후보 |
| `get_slow_queries`, `get_slow_log` | 누적·평균·최대 시간 또는 횟수 순 SQL 요약. 로그 조회는 TABLE 기록 활성화와 `mysql.slow_log` 접근 필요 |
| `get_query_execution_plan`, `get_full_table_scans`, `get_statement_errors`, `get_statement_cpu` | 백엔드 연결 ID로 실행 중인 SQL의 EXPLAIN 조회, 스캔 지표, SQL별 오류와 CPU. CPU는 8.0.28 이상 및 `events_statements_cpu` 필요 |
| `get_table_io_stats`, `get_file_io_stats`, `get_wait_events`, `get_memory_usage` | 테이블·파일 입출력, 누적 대기, 전역·스레드별 계측 메모리 |
| `get_user_list`, `get_user_privileges`, `get_security_audit` | 계정 설정, SHOW GRANTS 및 8 이상에서 지정한 역할의 권한 확장, 일부 정적 권한과 계정 위험 점검 |
| `get_replication_status`, `get_group_replication_status`, `get_gtid_status` | 복제 채널 상태·오류·지연, 그룹 구성원, GTID 집합 |
| `get_binary_logs`, `get_backup_readiness`, `get_error_log` | 바이너리 로그 파일·위치·보존 설정, 내구성 설정, Performance Schema 최근 오류(8.0.22 이상) |

- SQL 요약, 테이블 입출력, 데이터 잠금 도구에서 `database_name`은 기본 SQL 스키마나
  대상 객체 스키마를 필터링합니다. 생략하면 여러 스키마를 조회합니다. 활성 세션에는 `db_filter`를 사용합니다.
- `scope="session"`은 새 조회 연결의 상태를 표시합니다. SQL 패턴별 요약은 빠른 쿼리도 포함합니다.
  요약의 `sort_by`는 `total`, `average`, `maximum`, `count` 중에서 선택합니다.
- 새 진단 목록 도구에서 `limit`을 받는 경우 1~500행을 지정할 수 있으며 기본값은 20행입니다.
  로그 정렬이나 엔진 상태 조회에는 비용이 들 수 있습니다.
- 같은 권한으로 조회하고 이전 결과의 `snapshot` 객체를 `previous`에 전달하여 크기 추정치를 비교합니다.
  서버가 이력을 저장하지 않습니다. 호스트 디스크 여유 공간과 실제 백업·복구 성공 여부는 외부 자료로 확인하세요.
- 결과에 SQL, 계정, 행 데이터와 경로가 포함될 수 있습니다. `include_sql`, `include_message`,
  `include_body`의 기본값은 `false`입니다. 신뢰할 수 있는 클라이언트를 사용하고 민감한 결과는 외부 제공자에 보내지 마세요.
- [접근 권한](docs/configuration.ko.md#최소-권한-계정)을 확인하세요. 계측이 없거나 꺼져 있으면
  빈 결과나 0이 나올 수 있습니다. 관찰된 조회가 0회라는 이유만으로 인덱스 삭제를 결정하지 마세요.

## 사용 예시

### Claude Desktop 연동

**방법 1. 로컬 MCP(`stdio`)**

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "command": "uvx",
      "args": ["--python", "3.12", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": "13306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "changeme",
        "MYSQL_DATABASE": "test_ecommerce"
      }
    }
  }
}
```

**방법 2. 원격 MCP(`streamable-http`)**

Claude Desktop에는 [로컬 브리지](docs/claude-desktop-guide.ko.md#npx로-기존-docker-http-서버-연결)나
[원격 사용자 지정 커넥터](docs/claude-desktop-guide.ko.md#원격-사용자-지정-커넥터)를 사용합니다.
아래 예시는 JSON 설정에서 HTTP 주소를 직접 받는 MCP 클라이언트에 적용합니다.

**MCP 클라이언트를 실행하는 호스트의 설정**

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "type": "streamable-http",
      "url": "http://localhost:18004/mcp"
    }
  }
}
```

**Bearer 토큰 인증을 사용하는 설정**

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "type": "streamable-http",
      "url": "http://localhost:18004/mcp",
      "headers": {
        "Authorization": "Bearer your-secure-secret-key-here"
      }
    }
  }
}
```

“MySQL 서버에서 지원하는 기능과 버전을 보여줘.”

![Claude Desktop 연동 화면](img/screenshot-claude-desktop-001.png)

“테이블 관계를 Mermaid 다이어그램으로 그려줘.”

![Claude Desktop 연동 화면](img/screenshot-claude-desktop-002.png)

**선택 사항. 로컬 소스로 실행**

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/MCP-MySQL-Ops", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": "13306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "changeme",
        "MYSQL_DATABASE": "test_ecommerce"
      }
    }
  }
}
```

### MCP 서버 단독 실행

#### PyPI 패키지를 uvx로 실행(권장)

```bash
# Stdio mode
uvx --python 3.12 mcp-mysql-ops \
  --type stdio

# HTTP mode
uvx --python 3.12 mcp-mysql-ops \
  --type streamable-http \
  --host 127.0.0.1 \
  --port 8000 \
  --log-level DEBUG
```

#### 로컬 소스로 실행

```bash
# Method 1: Using installed console script (after pip install -e .)
mcp-mysql-ops --type stdio
mcp-mysql-ops --type streamable-http --host 127.0.0.1 --port 8000 --log-level DEBUG

# Method 2: Using module execution
export PYTHONPATH=/path/to/MCP-MySQL-Ops/src
python -m mcp_mysql_ops --type stdio
python -m mcp_mysql_ops --type streamable-http --host 127.0.0.1 --port 8000 --log-level DEBUG
```

### 여러 MySQL 인스턴스 연결

여러 서버에 연결하려면 서버별로 MCP 프로세스와 연결 설정을 분리합니다.

```json
{
  "mcpServers": {
    "MySQL-A": {
      "command": "uvx",
      "args": ["--python", "3.12", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "a.foo.com",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "password",
        "MYSQL_DATABASE": "information_schema"
      }
    },
    "MySQL-B": {
      "command": "uvx",
      "args": ["--python", "3.12", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "b.bar.com",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "password",
        "MYSQL_DATABASE": "information_schema"
      }
    }
  }
}
```

---

## MySQL과 Compose 환경 변수

예제 설정은 `.env.example`의 값입니다. 기본값의 대시(-)는 Compose나 서버에서 별도 기본값을
지정하지 않는다는 뜻입니다. HTTP 인증과 OpenWebUI 환경 변수는 [사용법과 설정](#-사용법과-설정)을 참고하세요.

| 변수 | 설명 | 기본값 | 예제 설정 |
| --- | --- | --- | --- |
| `PYTHONPATH` | MCP 서버를 가져올 때 사용하는 Python 모듈 검색 경로 | - | `/app/src` |
| `MCP_LOG_LEVEL` | 로그 수준(DEBUG, INFO, WARNING, ERROR, CRITICAL) | `INFO` | `INFO` |
| `FASTMCP_TYPE` | MCP 전송 방식 | `stdio` | `streamable-http` |
| `FASTMCP_HOST` | HTTP 바인딩 주소(`0.0.0.0`은 모든 인터페이스) | `127.0.0.1` | `0.0.0.0` |
| `FASTMCP_PORT` | MCP HTTP 포트 | `8000` | `8000` |
| `MYSQL_VERSION` | 예제 MySQL 컨테이너 이름에 붙이는 버전 표기 | - | `8` |
| `MYSQL_HOST` | MySQL 호스트 이름 또는 IP 주소 | `localhost` | `host.docker.internal` |
| `MYSQL_PORT` | MySQL 포트 | `3306` | `13306` |
| `MYSQL_USER` | MySQL 연결 사용자 | `root` | `root` |
| `MYSQL_PASSWORD` | MySQL 비밀번호 | 빈 문자열 | `changeme` |
| `MYSQL_DATABASE` | 연결의 기본 데이터베이스 | `mysql` | `test_ecommerce` |
| `MYSQL_ROOT_HOST` | 예제 MySQL 컨테이너에서 root 접속을 허용할 호스트 패턴 | - | `%` |
| `MYSQL_ROOT_PASSWORD` | 예제 MySQL 컨테이너 초기화에 쓰는 root 비밀번호 | - | `changeme` |
| `DOCKER_BIND_ADDRESS` | Compose 공개 포트가 바인딩되는 호스트 주소 | `127.0.0.1` | `127.0.0.1` |
| `DOCKER_EXTERNAL_PORT_OPENWEBUI` | OpenWebUI에 매핑하는 호스트 포트 | - | `3004` |
| `DOCKER_EXTERNAL_PORT_MCP_SERVER` | MCP 서버에 매핑하는 호스트 포트 | - | `18004` |
| `DOCKER_EXTERNAL_PORT_MCPO_PROXY` | MCPO 프록시에 매핑하는 호스트 포트 | - | `8004` |

`MYSQL_DATABASE`는 별도로 데이터를 조회할 스키마를 지정하지 않았을 때 쓰는 기본 데이터베이스입니다.
예제 MySQL 컨테이너는 데이터 디렉터리를 처음 초기화할 때 이 이름의 데이터베이스를 만듭니다.

**예제 권한 설정**

- 초기화 스크립트는 `MYSQL_USER` 계정이 없으면 생성합니다.
- `test_ecommerce`, `test_analytics`, `test_inventory`, `test_hr`에 모든 권한을 부여합니다.
- 다른 스키마에 접근하려면 해당 권한을 별도로 부여합니다.
- Performance Schema의 읽기 권한은 관리자가 따로 부여합니다. [최소 권한 계정](docs/configuration.ko.md#최소-권한-계정)을 참고하세요.

---

## 사전 요구 사항

### 최소 요구 사항

- MySQL **5.7.9** 이상. [검증 버전과 제약](docs/configuration.ko.md#mysql-compatibility)을 확인하세요.
- 로컬 소스 설치에는 Python 3.12
- MCP 서버에서 MySQL 서버로의 네트워크 연결
- 사용하는 도구에 필요한 시스템 스키마(`information_schema`, `performance_schema`)의 읽기 접근

### 로컬 Compose 모니터링

예제 서버(`mysql:8`)와 통합 테스트 서버 세 대는 같은 [monitoring.cnf](mysql/conf.d/monitoring.cnf)를
읽기 전용으로 마운트합니다. `MYSQL_VERSION`은 예제 컨테이너 이름에만 사용합니다.
버전을 비교하려면 예제 데이터 디렉터리를 공유하지 않는 [테스트 스택](docs/development.ko.md#local-checks)을 사용하세요.

이 설정은 대기·실행 단계·SQL·트랜잭션 이력과 메모리 계측을 켜고 1초를 넘는 쿼리를 FILE과 TABLE에 기록합니다.
SQL CPU 수집에는 8.0.28 이상이, `information_schema_stats_expiry=0`으로 통계 캐시를 끄려면 8.0.3 이상이 필요합니다.
이전 버전은 이 선택 설정에 대해 경고할 수 있습니다. 상세 계측은 부하를 늘리고 로그에 민감한 SQL이 남을 수 있습니다.
외부 DB용 Compose 스택은 MySQL 설정을 변경하지 않습니다.

파일을 수정한 뒤 저장소 루트에서 MySQL 컨테이너만 재생성합니다.
클라이언트 연결이 끊기고 메모리 이력이 초기화되며 데이터 볼륨은 유지됩니다.

```bash
docker compose up -d --no-deps --force-recreate --wait mysql
```

`get_monitoring_capabilities`를 확인한 뒤 예제 서버에 접속한 MySQL 클라이언트에서 아래 쿼리를 실행합니다.
`get_statement_cpu`, `get_slow_log`와 이력 도구로 결과를 확인합니다.
테이블 로그를 읽으려면 `mysql.slow_log`의 SELECT 권한이 필요합니다.

```sql
SELECT BENCHMARK(50000, SHA2('monitoring-test', 256)), SLEEP(1.1);
```

이력 버퍼가 가득 차면 오래된 이벤트부터 덮어씁니다. SQL 이력의 Performance Schema `thread_id`와
`event_id`를 단계 조회의 `thread_id`와 `statement_event_id`에 각각 전달하세요.
`include_sql=true`로 SQL 원문을 조회합니다. DDL 진행률은 실행 중인 InnoDB ALTER TABLE의
계측 가능한 단계에만 표시됩니다. 완료 전까지 추정 작업량은 달라질 수 있습니다.

### 외부 MySQL 8 서버의 선택 설정

**성능 모니터링 설정**

다음 설정으로 일부 MCP 도구에서 더 자세한 성능 정보를 볼 수 있습니다.

- **`get_server_metrics`**는 Performance Schema의 전역 카운터를 사용합니다.
- **`get_index_usage_stats`**는 Performance Schema의 테이블 통계를 사용합니다.
- **`get_connection_info`**는 5.7.39 이상인 5.7 계열과 8.0.22 이상인 8.x 계열에서 Performance Schema를 사용합니다.

설정을 바꾼 뒤 MySQL 클라이언트에서 적용 여부를 확인합니다.

```sql
SHOW VARIABLES LIKE 'performance_schema';
SHOW VARIABLES LIKE 'information_schema_stats_expiry';
```

#### 방법 1. MySQL 설정 파일 수정(직접 관리하는 서버에 권장)

MySQL 서버의 `my.cnf` 또는 `my.ini`에 추가합니다.

```ini
[mysqld]
# Performance Schema (usually enabled by default in MySQL 8.0+)
performance_schema = ON

# Enhanced statistics collection
information_schema_stats_expiry = 0  # Real-time statistics (use 86400 for cached)

# Optional: Enhanced query logging (use carefully in production)
# slow_query_log = ON
# slow_query_log_file = /var/log/mysql/slow.log
# long_query_time = 2
```

설정을 저장한 뒤 MySQL 서버를 다시 시작합니다.

#### 방법 2. MySQL 시작 옵션

Docker나 명령행에서 MySQL을 실행할 때 시작 옵션으로 지정할 수 있습니다.

```bash
# Docker example
docker run -d \
  -e MYSQL_ROOT_PASSWORD=mypassword \
  mysql:8.0 \
  --performance-schema=ON \
  --information-schema-stats-expiry=0

# Direct mysqld command
mysqld \
  --performance-schema=ON \
  --information-schema-stats-expiry=0
```

#### 방법 3. MySQL 8.0 이상의 동적 설정과 관리형 서비스

`my.cnf`를 수정할 수 없는 AWS RDS, Azure, GCP 등 관리형 MySQL에서는
서비스가 허용하는 설정 경로와 권한을 확인합니다. 권한이 있는 MySQL 관리 세션에서
동적 변수는 SQL로 설정할 수 있습니다.

```sql
-- Enable real-time statistics (requires SUPER privilege or SYSTEM_VARIABLES_ADMIN)
SET GLOBAL information_schema_stats_expiry = 0;

-- Verify Performance Schema status (usually enabled by default)
SHOW VARIABLES LIKE 'performance_schema';

-- Optional: Enable slow query log for enhanced monitoring
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2;
```

현재 세션에서만 시험하려면 다음을 실행합니다.

```sql
-- Set for current session only (temporary)
SET SESSION information_schema_stats_expiry = 0;
```

---

## RDS 및 Aurora MySQL 호환성

각 관리형 서버에서 허용되는 권한과 계측 상태를 확인하세요. 서비스 제한에 따라 개별 진단 도구를
사용하지 못할 수 있습니다. 로컬 컨테이너 테스트는 MySQL과 ProxySQL을 대상으로 합니다.
관리형 서비스는 이 테스트 범위에 포함되지 않습니다.

## 요청 예시

- 현재 InnoDB 잠금 대기에서 차단하는 연결 ID와 대기 중인 연결 ID를 보여줘.
- 이 데이터베이스의 추정 크기를 이전 스냅샷과 비교해줘.
- 선택한 데이터베이스의 SQL 패턴을 최대 실행 시간 순으로 보여줘.
- 복제 오류를 알려주고 지연 값을 조회할 수 없는 채널을 표시해줘.
- 현재 계정에 부여된 권한과 그 권한으로 조회할 수 있는 범위를 설명해줘.

### 💡 자연어 요청 예시

도구를 시험할 때 실제 사용자가 보낼 요청으로 확인하세요.

- ✅ “현재 서버 상태와 주요 성능 지표를 보여줘.”
- ❌ “get_server_status를 실행해.”

**모니터링 예시**

- 어떤 데이터베이스가 있고 각각 얼마나 많은 공간을 사용해?
- 전자상거래 데이터베이스의 테이블 목록과 크기를 보여줘.
- 행이 가장 많거나 인덱스가 가장 큰 테이블은 뭐야?
- 현재 연결과 각 연결의 활동을 보여줘.
- `test_ecommerce`의 스키마 구조를 분석해줘.
- MySQL 서버 설정과 성능 상태를 보여줘.
- 모든 사용자와 데이터베이스별 권한을 보여줘.
- 인덱스 최적화를 검토할 만한 테이블을 찾아줘.

`database_name`을 선언하는 도구에서만 이 매개변수를 사용할 수 있습니다. 도구 설명에서 적용 범위를 확인하세요.

## 문제 해결

### 연결 문제

1. MySQL 서버가 실행 중인지 확인합니다.
2. `.env`의 연결 매개변수를 확인합니다.
3. MCP 서버에서 MySQL 호스트와 포트에 접근할 수 있는지 확인합니다.
4. 사용자 계정의 인증과 권한을 확인합니다.

### 설정 문제

1. **`Access denied` 오류**. MySQL에서 사용자 권한을 확인합니다.

   ```sql
   SHOW GRANTS FOR 'username'@'host';
   ```

   **모니터링 계정 예시**. MySQL 관리자로 접속해 호스트, 스키마, 비밀번호 자리표시자를 바꿉니다.
   [사용하는 도구](docs/configuration.ko.md#최소-권한-계정)에 필요한 권한을 추가합니다.

   ```sql
   CREATE USER 'monitoring'@'client-host' IDENTIFIED BY 'replace-with-a-strong-password';
   GRANT SELECT ON your_database.* TO 'monitoring'@'client-host';
   ```

2. **Performance Schema의 `Table doesn't exist` 오류**. Performance Schema가 켜져 있는지 확인합니다.

   ```sql
   SHOW VARIABLES LIKE 'performance_schema';  -- Should be 'ON'
   ```

   MySQL 8.0 이상은 기본으로 Performance Schema를 켜지만 서버 설정에 따라 꺼져 있을 수 있습니다.

3. **데이터베이스 정보 누락**. Information Schema 접근과 통계 캐시 설정을 확인합니다.

   ```sql
   SHOW VARIABLES LIKE 'information_schema_stats_expiry';
   SELECT COUNT(*) FROM information_schema.tables;
   ```

   MySQL 8.0.3 이상에서 현재 통계를 매번 읽도록 설정하려면 다음을 실행합니다.

   ```sql
   SET GLOBAL information_schema_stats_expiry = 0;
   ```

4. **변경 사항 적용 방법**

   - **직접 관리하는 서버**는 `my.cnf`에 시작 설정을 적용하고 MySQL을 다시 시작합니다.
   - **관리형 서비스**는 동적 변수에 `SET GLOBAL`을 사용하거나 파라미터 그룹 등 서비스 설정을 사용합니다.
   - **현재 세션에서 시험**할 때는 `SET SESSION`을 사용합니다.

### 성능 문제

1. `limit`을 받는 도구는 이 매개변수로 결과 행 수를 줄일 수 있습니다.
2. 부하가 낮은 시간대에 모니터링을 실행합니다.
3. 분석 전 데이터베이스 부하를 확인합니다.
4. 통계 캐시 사용이 필요한 경우 `information_schema_stats_expiry`를 확인합니다.

### 버전 호환성 문제

[도구 호환성 표](#tool-compatibility-matrix)를 참고하세요.

1. **버전과 주요 기능을 먼저 확인합니다.**

   ```bash
   # "Use get_server_info to check version and available features"
   ```

2. **버전별 사용 범위를 확인합니다.**

   - **MySQL 8.x**는 [버전 요구 사항](docs/configuration.ko.md#mysql-compatibility)과 계측을 확인합니다.
   - **MySQL 5.7.9 이상인 5.7 계열**은 SQL CPU, Performance Schema 오류 로그, 역할 권한 확장을 지원하지 않습니다.
   - **5.7.9 이전**은 프로젝트의 최소 대상 버전보다 낮습니다.

3. **조회 가능한 범위가 예상보다 좁은 경우**

   - `SELECT VERSION();`으로 MySQL 버전을 확인합니다.
   - `SHOW VARIABLES LIKE 'performance_schema';`로 Performance Schema를 확인합니다.
   - 필요한 계측 기능이 있는 MySQL 버전으로 업그레이드할 수 있는지 확인합니다.

### Docker 관련 문제

1. **포트 충돌**. 일반 MySQL 포트 3306과의 충돌을 줄이기 위해 예제는 13306을 사용합니다.
   호스트에서 `netstat -an | grep 13306`으로 사용 중인지 확인할 수 있습니다.

2. **컨테이너 시작 문제**. 저장소에서 Compose 로그를 확인합니다.

   ```bash
   docker compose logs mysql
   docker compose logs mcp-server
   ```

3. **데이터 보존 문제**. 예제 MySQL 데이터 볼륨의 마운트를 확인합니다.

   ```bash
   docker volume ls
   docker volume inspect mysql-data-mcp-mysql-ops
   ```

---

## 🚀 사용자 도구 추가

다음 절차를 따라 MCP 서버에 도구를 추가합니다.

### 추가 절차

#### 1. 보조 함수 추가(선택 사항)

재사용할 데이터 조회 함수를 `src/mcp_mysql_ops/functions.py`에 추가합니다.
아래 예시의 데이터 연결과 조회 함수는 대상 서비스에 맞게 구현합니다.

```python
async def get_your_custom_data(target_resource: str = None) -> List[Dict[str, Any]]:
    """Your custom data retrieval function."""
    # Example implementation - adapt to your service
    data_source = await get_data_connection(target_resource)
    results = await fetch_data_from_source(
        source=data_source,
        filters=your_conditions,
        aggregations=["count", "sum", "avg"],
        sorting=["count DESC", "timestamp ASC"]
    )
    return results
```

#### 2. MCP 도구 작성

`src/mcp_mysql_ops/mcp_main.py`에 도구 함수를 추가합니다.

```python
@mcp.tool()
async def get_your_custom_analysis(limit: int = 50, target_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Brief description of what your tool does

    [Exact Functionality]:
    - Feature 1: Data aggregation and analysis
    - Feature 2: Resource monitoring and insights
    - Feature 3: Performance metrics and reporting

    [Required Use Cases]:
    - When user asks "your specific analysis request"
    - Your business-specific monitoring needs

    Args:
        limit: Maximum results (1-100)
        target_name: Target resource/service name

    Returns:
        Formatted analysis results
    """
    try:
        limit = max(1, min(limit, 100))  # Always validate input

        results = await get_your_custom_data(target_resource=target_name)

        if results:
            results = results[:limit]

        return format_table_data(results, f"Custom Analysis (Top {len(results)})")

    except Exception as e:
        logger.error(f"Failed to get custom analysis: {e}")
        return f"Error: {str(e)}"
```

#### 3. 가져오기 구문 수정(필요한 경우)

`src/mcp_mysql_ops/mcp_main.py`에서 보조 함수를 가져옵니다.

```python
from .functions import (
    # ...existing imports...
    get_your_custom_data,  # Add your new function
)
```

#### 4. 도구 문서 작성(권장)

- 도구의 목적, 매개변수와 사용 사례를 docstring에 작성합니다. 클라이언트가 이 설명을 모델에 전달합니다.
- [분야별 요청 예시](docs/usage-guide.ko.md#example-queries-by-area)에 요청 예시를 추가합니다.
- 여러 도구에 공통으로 적용되는 규칙이 변경될 때 `src/mcp_mysql_ops/server_instructions.md`를 수정합니다.
  서버 지침은 4,096자 이내로 유지합니다.

#### 5. 도구 테스트

```bash
# Local testing
./scripts/run-mcp-inspector-local.sh

# Or with Docker
docker compose up -d
docker compose logs -f mcp-server

# Test with natural language:
# "Show me your custom analysis"
# "Get custom analysis for target_name"
```

---

## 개발

### 테스트 및 디버깅

```bash
# Test with MCP Inspector
./scripts/run-mcp-inspector-local.sh

# Direct execution methods for debugging
# Method 1: Console script (after pip install -e .)
pip install -e .
mcp-mysql-ops --log-level DEBUG

# Method 2: Module execution
PYTHONPATH=src python -m mcp_mysql_ops --log-level DEBUG

# Test with different MySQL versions
# Modify MYSQL_HOST in .env to point to different MySQL instances

# Run tests (if you add any)
uv run pytest
```

### 버전 호환성 테스트

[통합 테스트 실행](docs/development.ko.md#local-checks)을 참고하고 실행 중인 설정을
[버전별 실측 결과](docs/configuration.ko.md#mysql-compatibility)와 비교하세요.

---

## 보안 참고 사항

- 등록된 도구는 모두 읽기 전용입니다.
- 연결마다 `SET SESSION TRANSACTION READ ONLY`를 실행해 MySQL 세션을 읽기 전용으로 설정합니다.
- `get_user_list`는 계정 비밀번호 해시를 SQL 안에서 마스킹합니다. SQL과 엔진 상태에는 민감한 정보가 포함될 수 있습니다.
- 서버는 미리 정의된 조회를 수행합니다. 값은 바인딩하고 객체 이름은 인용 처리합니다.
- 도구에서 필요한 권한만 부여하세요. [읽기 전용 동작](docs/configuration.ko.md#읽기-전용-동작)과
  [최소 권한 계정](docs/configuration.ko.md#최소-권한-계정)을 참고하세요.

---

## 기여

오타 수정, 새 모니터링 도구 추가, 문서 개선 등으로 참여할 수 있습니다.

- 🐛 이슈나 버그 보고
- 💡 MySQL 모니터링 기능 제안
- 📝 문서 개선
- 🚀 Pull request 제출
- ⭐ 프로젝트가 유용하다면 GitHub에서 별표 누르기

새 도구를 추가할 때는 `mcp_main.py`의 기존 `@mcp.tool()` 함수를 참고하세요.

### 릴리스 게시

저장소에서 릴리스 커밋에 annotated tag(주석이 있는 태그)를 만들고 push합니다.
`X.Y.Z`를 릴리스 버전으로 바꿉니다.

```bash
git tag -a X.Y.Z -m X.Y.Z && git push origin X.Y.Z
```

`CHANGELOG.md`는 Git 추적에서 제외하는 생성 파일입니다. GitHub Actions는 TestPyPI와 PyPI에
패키지를 게시하기 전에 push한 태그까지의 변경 이력을 생성하고, 해당 태그의 GitHub Release에
MCP Bundle과 함께 첨부합니다.

---

## MCPO Swagger 문서

MCPO의 Swagger 문서는 http://localhost:8004/mcp-mysql-ops/docs 에서 확인할 수 있습니다.

![MCPO Swagger API 문서 화면](img/screenshot-swagger-api-docs.png)

---

## 라이선스

[MIT 라이선스](LICENSE)에 따라 사용, 수정 및 배포할 수 있습니다.

---

## ⭐ 다른 프로젝트

- [MCP-PostgreSQL-Ops](https://github.com/call518/MCP-PostgreSQL-Ops)
- [MCP-Airflow-API](https://github.com/call518/MCP-Airflow-API)
- [MCP-Ambari-API](https://github.com/call518/MCP-Ambari-API)
- [LogSentinelAI - LLB 기반 로그 분석기](https://github.com/call518/LogSentinelAI)
