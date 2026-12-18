# Claude Desktop 연결 안내

[한국어 README](../README.ko.md) · [English](claude-desktop-guide.md)

아래 연결 방식 중 하나를 선택하세요. [계정 권한과 MySQL 버전](configuration.ko.md#mysql-compatibility)을 확인하고
연결한 뒤 [예제 요청](usage-guide.ko.md)을 실행해 보세요.

## MCPB 설치

Claude Desktop을 실행하는 컴퓨터에서 MySQL 서버에 접근할 수 있어야 합니다.
공개할 모니터링 정보에 필요한 권한만 부여한 MySQL 계정을 준비하세요.

1. 최신 [GitHub Release](https://github.com/call518/MCP-MySQL-Ops/releases)에서
   `mcp-mysql-ops-<version>.mcpb`를 내려받습니다.
2. Claude Desktop의 **Settings → Extensions → Advanced settings → Install Extension…**을 엽니다.
3. 내려받은 번들을 선택합니다.
4. `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`를 입력합니다.
   Claude Desktop은 비밀번호를 민감한 값으로 저장합니다.
5. 대화에서 “MySQL 서버 버전과 가동 시간을 알려줘”라고 요청합니다.

번들은 uv와 Python 3.12를 사용해 로컬에서 stdio(표준 입출력)로 서버를 실행합니다.
이 방식에서는 HTTP 전송, Bearer 인증, OpenWebUI 및 MCPO 설정을 사용하지 않습니다.

## 다른 로컬 방식의 설정 파일

Claude Desktop에서 **Settings → Developer → Edit Config**를 열거나 운영체제에 맞는 파일을 편집합니다.

- macOS 경로는 `~/Library/Application Support/Claude/claude_desktop_config.json`입니다.
- Windows 경로는 `%APPDATA%\Claude\claude_desktop_config.json`입니다.
- Linux 경로는 `~/.config/Claude/claude_desktop_config.json`입니다.

기존 `mcpServers` 객체에 선택한 항목을 병합한 뒤 Claude Desktop을 완전히 종료하고 다시 실행합니다.
이 파일에는 인증 정보가 평문으로 저장되므로 접근을 제한하고 커밋하지 마세요.

## uvx로 PyPI 패키지 실행

[uv](https://docs.astral.sh/uv/)와 최초 다운로드를 위한 네트워크 연결이 필요합니다.
다음 명령으로 실행 환경을 미리 준비합니다.

```bash
uvx --python 3.12 mcp-mysql-ops --help
```

Claude Desktop의 MCP 설정에 다음 서버를 추가합니다. 예제의 접속 정보는 실제 환경에 맞게 바꿉니다.

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "command": "uvx",
      "args": ["--python", "3.12", "mcp-mysql-ops", "--type", "stdio"],
      "env": {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "monitoring_user",
        "MYSQL_PASSWORD": "<MYSQL_PASSWORD>",
        "MYSQL_DATABASE": "mysql"
      }
    }
  }
}
```

설정을 바꾼 뒤 Claude Desktop을 다시 시작합니다.

## uv로 저장소 소스 실행

아직 배포되지 않은 변경을 확인할 때 사용합니다. `/path/to/MCP-MySQL-Ops`에는 저장소 절대 경로를 입력합니다.
Windows에서는 Windows 파일 시스템에 복제하고 JSON에서 역슬래시를 두 번 씁니다.

```bash
git clone https://github.com/call518/MCP-MySQL-Ops.git /path/to/MCP-MySQL-Ops
uv --directory /path/to/MCP-MySQL-Ops sync
```

```json
{
  "mcpServers": {
    "mcp-mysql-ops-source": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/MCP-MySQL-Ops",
        "run",
        "mcp-mysql-ops",
        "--type",
        "stdio"
      ],
      "env": {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "monitoring_user",
        "MYSQL_PASSWORD": "<MYSQL_PASSWORD>",
        "MYSQL_DATABASE": "mysql"
      }
    }
  }
}
```

`git pull`로 소스를 갱신했다면 Claude Desktop을 다시 시작해 변경을 반영합니다.

## npx로 기존 Docker HTTP 서버 연결

Claude Desktop의 로컬 설정은 stdio 명령을 시작합니다. Compose의 `mcp-server`를 사용하려면
Node.js 18 이상을 설치하고 버전을 고정한 외부 브리지 `mcp-remote`를 사용합니다.
MCP의 `/mcp` 주소를 입력하세요. MCPO의 OpenAPI 주소는 이 연결에 사용할 수 없습니다.

`REMOTE_AUTH_ENABLE=false`인 로컬 환경에서는 다음 설정을 사용합니다.

```json
{
  "mcpServers": {
    "mcp-mysql-ops-docker": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote@0.15.2",
        "http://127.0.0.1:18004/mcp",
        "--transport",
        "http-only"
      ]
    }
  }
}
```

인증을 켰다면 다음 설정에서 자리표시자를 서버의 키로 바꿉니다.

```json
{
  "mcpServers": {
    "mcp-mysql-ops-docker": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote@0.15.2",
        "http://127.0.0.1:18004/mcp",
        "--transport",
        "http-only",
        "--header",
        "Authorization:${REMOTE_SECRET_KEY}"
      ],
      "env": {
        "REMOTE_SECRET_KEY": "Bearer <REMOTE_SECRET_KEY>"
      }
    }
  }
}
```

값에 `Bearer ` 접두사와 공백을 포함합니다. 일반 HTTP는 루프백에서만 사용하고 다른 호스트에는 HTTPS를 사용합니다.

## 원격 사용자 지정 커넥터

Claude의 **Customize → Connectors → Add custom connector**에서 구성합니다.
이 방식은 로컬 JSON 파일과 별개입니다. Anthropic 클라우드에서 접근 가능한 공개 HTTPS 주소가 필요합니다.
localhost, 사설망 및 VPN에서만 접근 가능한 주소는 사용할 수 없습니다.

이 서버는 OAuth를 구현하지 않습니다. `REMOTE_AUTH_ENABLE=true`일 때 **No sign-in**을 선택하고
조직에서 사용자 지정 요청 헤더를 허용한다면 `authorization: Bearer <REMOTE_SECRET_KEY>`를 추가합니다.
토큰 보유자는 구성된 MySQL 계정을 사용할 수 있습니다. 최소 권한 계정을 사용하고 인증이 없는 서버를 외부에 노출하지 마세요.

## 문제 해결

- 연결 거부 시 데스크톱에서 보이는 호스트와 포트, 방화벽, MySQL 수신 주소를 확인합니다.
- 접근 거부 시 계정과 필요한 조회 권한을 확인합니다.
- Performance Schema 결과가 없으면 계측 활성화 상태와 메타데이터 접근 권한을 확인합니다.
- 번들 설치가 실패하면 릴리스에서 확장자가 `.mcpb`인 파일을 선택했는지 확인합니다.
