# Docker Compose로 OpenWebUI 연결하기

[한국어 README](../README.ko.md) · [English](openwebui-guide.md)

## 구성 요소와 연결 경로

OpenWebUI `v0.13.3`은 MCP 서버에 직접 연결할 수 있습니다. MCPO는 MCP 도구를 OpenAPI로 제공하는
선택적 프록시입니다. 아래 두 경로 중 하나를 선택하세요.

| 항목 | MCP 직접 연결 | MCPO 경유 |
| --- | --- | --- |
| OpenWebUI 연결 유형 | `MCP (Streamable HTTP)` | `OpenAPI` |
| 컨테이너 URL | `http://mcp-server:8000/mcp` | `http://mcpo-proxy:8000/mcp-mysql-ops` |
| 호스트 URL | `http://localhost:18004/mcp` | `http://localhost:8004/mcp-mysql-ops` |
| REST 문서 | 없음 | `http://localhost:8004/mcp-mysql-ops/docs` |
| 선택 기준 | 클라이언트가 MCP 지원 | 클라이언트에 OpenAPI 필요 |

MCPO 이미지에는 `mcpo==0.0.20`, `mcp==1.30.0`, `fastapi==0.128.0`이 고정되어 있습니다.
MCPO 0.0.20은 MCP 1.x의 Streamable HTTP 클라이언트를 사용하며 MCP 2.x와 호환되지 않습니다.
프록시 의존성은 MCP 서버 프로젝트와 분리되어 있습니다.

## 준비 사항

- Git과 Compose 플러그인이 포함된 Docker
- 도구 호출을 지원하는 모델과 모델 제공자
- 예제 MySQL 서비스 또는 `docker-compose.custom-db.yml`로 연결할 외부 MySQL 서버
- 기본 호스트 바인딩은 `127.0.0.1`입니다. `DOCKER_BIND_ADDRESS` 설정으로 바꿀 수 있습니다.

## 1. 설정 파일 준비

새로 복제한 저장소에서 실행합니다.

```bash
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 .env mcp-config.json.http.local
openssl rand -hex 32
vi .env
vi mcp-config.json.http.local
```

생성한 값을 `.env`의 `WEBUI_SECRET_KEY`에 저장하고 MySQL 접속 정보를 설정합니다.
`REMOTE_AUTH_ENABLE=true`라면 긴 임의의 `REMOTE_SECRET_KEY`를 설정하고
Git이 무시하는 MCPO 로컬 파일의 `<REMOTE_SECRET_KEY>`도 같은 값으로 바꿉니다.
추적되는 템플릿에 실제 키를 기록하지 마세요.

## 2. 실행 환경 선택

예제 MySQL과 초기화 서비스를 포함하려면 다음 명령을 사용하세요.
[공통 계측 설정과 버전별 결과](configuration.ko.md#mysql-compatibility)를 확인할 수 있습니다.

```bash
docker compose up -d
docker compose ps
```

<a id="use-an-existing-mysql-server"></a>

### 기존 MySQL 서버 사용

외부 DB를 사용할 경우 위 예제 환경 대신 `.env`에 `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`,
`MYSQL_PASSWORD`, `MYSQL_DATABASE`를 설정하고 다음 명령을 실행합니다.

```bash
docker compose -f docker-compose.custom-db.yml up -d
docker compose -f docker-compose.custom-db.yml ps
```

이 구성은 OpenWebUI, MCP 서버, MCPO만 실행합니다. 기존 MySQL을 생성하거나 설정을 변경하지 않습니다.

| 서비스 | 호스트 URL | 컨테이너 URL |
| --- | --- | --- |
| OpenWebUI | `http://localhost:3004` | `http://open-webui:8080` |
| MCP | `http://localhost:18004/mcp` | `http://mcp-server:8000/mcp` |
| MCPO | `http://localhost:8004/mcp-mysql-ops` | `http://mcpo-proxy:8000/mcp-mysql-ops` |

## 3. OpenWebUI 0.13 설정

두 연결 방식 모두 `http://localhost:3004`에서 첫 관리자 계정을 만들고 모델 제공자를 등록합니다.
도구 호출을 안정적으로 지원하는 모델을 선택합니다.

- OpenAI는 **Settings → Admin → Connections**에서 URL을 `https://api.openai.com/v1`,
  **Auth**를 Bearer로 설정하고 API 키를 입력합니다. 빠른 시작 구성의 **API Type**은
  **Chat Completions**입니다. [추론 설정](#reasoning-model-compatibility)과 함께 확인합니다.
- Docker 호스트의 Ollama 주소는 Compose에 `http://host.docker.internal:11434`로 설정되어 있습니다.
  컨테이너에서 접근할 수 있도록 Ollama 수신 주소를 확인합니다.
- 다른 OpenAI 호환 제공자는 **Settings → Admin → Connections**에 기본 URL과 API 키를 등록합니다.

새 대화에서 모델이 표시되는지 확인한 뒤 도구를 연결합니다.

### 3.1 MCP 직접 연결

**Settings → Admin → Tools → Integrations → External Tool Servers**에서 다음 연결을 추가합니다.

| 필드 | 값 |
| --- | --- |
| Type | `MCP (Streamable HTTP)` |
| URL | `http://mcp-server:8000/mcp` |
| Authentication | 인증 비활성 시 `None`, 활성 시 Bearer와 `REMOTE_SECRET_KEY` 값 |

### 3.2 MCPO 경유

OpenAPI를 사용하는 경우 같은 메뉴에서 아래 연결을 추가합니다.
MCPO는 `MCPO_CONFIG_FILE`이 지정하는 로컬 설정 파일을 읽기 전용으로 마운트합니다.

| 필드 | 값 |
| --- | --- |
| Type | `OpenAPI` |
| URL | `http://mcpo-proxy:8000/mcp-mysql-ops` |

### 3.3 도구 검색

**Settings → Admin → System → Interface → Chat**에서 **Tool Search**와
**Defer Built-in Tools**를 켜고 **Deferral Threshold**를 `0`으로 지정합니다.
새 대화마다 **Integrations → Tools**에서 연결을 활성화합니다.

예제 환경을 처음 시작할 때 MCPO를 생략하려면 2절의 기본 시작 명령 대신 다음 명령을 사용합니다.

```bash
docker compose up -d mysql mysql-init-data mcp-server open-webui
```

<a id="reasoning-model-compatibility"></a>

### 3.4 추론 모델 호환성

OpenAI 추론 모델에서는 연결의 **API Type**과 **Reasoning Effort**를 함께 설정합니다.
**Settings → Admin → Connections**에서 OpenAI 연결을 편집하고 다음 중 하나를 선택합니다.

| 구성 | API Type | Reasoning Effort | 결과 |
| --- | --- | --- | --- |
| 빠른 시작 기본값 | Chat Completions | `none` | 도구 사용, 모델 추론 끔 |
| 추론과 도구 함께 사용 | Responses | 모든 범위에서 Default | 모델의 기본 추론 수준 사용 |

OpenWebUI 0.13에서 Responses에 `reasoning_effort`를 전달하면 `none`도 오류가 발생할 수 있습니다.
Chat Completions에서 `none` 이외의 설정은 모델에 따라 함수 도구와 함께 사용할 때 오류가 날 수 있습니다.

처음 시작할 때 `.env.example`에서 복사한 다음 전역 기본값을 사용합니다.

```dotenv
DEFAULT_MODEL_PARAMS={"reasoning_effort":"none"}
```

`open-webui-data` 볼륨이 이미 있다면 관리자 화면에 저장된 기본값도 바꿉니다.
개별 모델과 대화 설정이 전역 기본값보다 우선할 수 있습니다.
이 매개변수를 거부하는 제공자가 있다면 전역값을 없애고 필요한 모델에만 적용합니다.

추론을 쓰려면 첫 실행 전 `DEFAULT_MODEL_PARAMS={}`로 설정하고 **API Type**을 Responses로 바꿉니다.
**Settings → Admin → Models → Model Defaults**와 **Settings → Admin → Models → 해당 모델 → Advanced Params**에서
**Reasoning Effort**를 Default로 설정합니다. 대화의 **Controls → Advanced Params**와
**Settings → General → Advanced Parameters**에서도 `reasoning_effort` 또는 `reasoning` 재정의를 제거하고
새 대화를 시작합니다. 기존 볼륨은 삭제하지 말고 관리자 설정을 갱신하세요.

## 4. 확인

“mcp-mysql-ops로 MySQL 서버 버전과 가동 시간을 보여줘”라고 요청합니다.
MCPO 경유 시 `http://localhost:8004/mcp-mysql-ops/docs`에서 생성된 작업 목록도 확인합니다.

## 문제 해결

- `401 Unauthorized`가 발생하면 `REMOTE_AUTH_ENABLE`, 서버 키, 로컬 MCPO의 Authorization 헤더,
  자리표시자 교체 및 컨테이너 재생성 여부를 확인합니다.
- `Unsupported parameter: 'reasoning_effort'` 또는 `Function tools with reasoning_effort are not supported`
  오류는 [3.4절](#reasoning-model-compatibility)의 API 유형과 모든 추론 설정을 맞추고 새 대화에서 확인합니다.
- 직접 연결만 동작하면 MCPO의 로컬 설정을 별도로 확인합니다.
- 컨테이너 안의 localhost는 해당 컨테이너입니다. 서비스 간에는 위 표의 컨테이너 URL을 사용합니다.
- MySQL 연결이 실패하면 MCP 컨테이너에서 `MYSQL_HOST` 이름을 해석할 수 있는지 확인합니다.
