# 개발 및 릴리스 안내

[한국어 README](../README.ko.md) · [English](development.md)

<a id="local-checks"></a>

## 로컬 검사

Python 3.12, uv 및 Docker Compose를 준비한 뒤 저장소 루트에서 실행합니다.

```bash
uv sync --extra dev
uv run pytest -q
for script in scripts/*.sh; do bash -n "$script" || exit 1; done
python -m json.tool mcpb/manifest.json
python -m json.tool mcp-config.json.http
```

단위 테스트는 `uv run pytest -m "not integration" -ra`, 통합 테스트는
`uv run pytest -m integration -ra`로 실행합니다. 두 CI 작업 모두 전체 테스트를 탐색합니다.
`docker_compose_mysql` 픽스처를 직접 또는 다른 픽스처를 통해 사용하는 테스트는 자동으로
통합 테스트로 분류됩니다. 그 밖의 통합 테스트에는 `@pytest.mark.integration`을 지정합니다.
새 테스트 파일을 CI에 따로 등록할 필요가 없습니다.

단위 테스트는 Git이 추적하는 Markdown 문서와 무시되지 않은 새 문서를 대상으로
표 안의 링크를 포함한 로컬 링크, 이미지, 제목 및 명시적 HTML 앵커를 검사합니다.
외부 URL과 코드 예시는 제외합니다. 이 검사만 실행하려면 `uv run pytest tests/test_markdown_links.py -q`를 사용하세요.

통합 테스트는 MySQL 5.7, 8.0, 8.4와 각 서버 앞에 ProxySQL 3.0을 실행합니다.
도구를 MySQL에 직접 연결하거나 ProxySQL을 거쳐 호출합니다. Docker가 필요합니다.
테스트가 직접 시작한 환경은 종료할 때 정리합니다. 같은 환경을 수동으로 시작하려면 다음 명령을 사용합니다.

```bash
docker compose -f tests/docker/docker-compose.test.yml \
  -f tests/docker/docker-compose.proxysql.yml up -d --wait
```

Compose 프로젝트 이름은 `test-mcp-mysql-ops`입니다. MySQL은 호스트 포트 3357, 3380, 3384,
ProxySQL은 6357, 6380, 6384를 사용합니다. 준비된 환경에서 `uv run pytest -q`를 실행하면
해당 서버를 재사용합니다. [실제 적용값](configuration.ko.md#mysql-compatibility)은
`tests/test_operations.py`의 `test_shared_monitoring_config`와
`test_instrumented_events`로 확인할 수 있습니다. 수동으로 시작한 환경은 직접 종료합니다.

```bash
docker compose -f tests/docker/docker-compose.test.yml \
  -f tests/docker/docker-compose.proxysql.yml down
```

## 로컬 MCPB 빌드

Node.js의 npx, Python 3와 unzip이 필요합니다. 빌드 스크립트는 고정된 버전의 MCPB CLI를 사용합니다.

```bash
scripts/build-mcpb.sh 0.0.0 /tmp/mcp-mysql-ops-mcpb-check
unzip -l /tmp/mcp-mysql-ops-mcpb-check/mcp-mysql-ops-0.0.0.mcpb
```

스크립트는 진입점, 매니페스트, 아이콘, 패키지 메타데이터, 잠금 파일, README, 라이선스와
`src/mcp_mysql_ops` 패키지를 포함합니다. `.env`, 로컬 MCP 설정, 테스트, 캐시 및 Git 메타데이터는 제외합니다.
매니페스트는 Python 3.12를 지정합니다. 잠금 파일의 PyO3 의존성은 Python 3.14까지 지원하므로
uv가 Python 3.15를 선택하면 빌드가 실패할 수 있습니다.

## Docker 이미지 빌드

```bash
docker build -f Dockerfile.MCP-Server -t mcp-mysql-ops-server:check .
docker build -f Dockerfile.MCPO-Proxy -t mcp-mysql-ops-mcpo:check .
```

MCP 서버 이미지는 `uv==0.7.20`으로 `uv.lock`에서 의존성을 내보냅니다. Compose는 소스 코드를 마운트합니다.
MCPO는 OpenAPI 호환 프록시로, 서버의 런타임 의존성과 분리해
`mcpo==0.0.20`, `mcp==1.30.0`, `fastapi==0.128.0`을 사용합니다.

## 릴리스 절차

`v1.0.1`과 같은 정규 버전 태그로 다음 작업이 시작됩니다.

1. 릴리스 자동화 테스트 실행
2. wheel과 소스 배포판 빌드 및 버전 확인
3. MCPB 검사 및 패키징
4. Trusted Publishing(신뢰할 수 있는 게시 방식)으로 TestPyPI와 PyPI에 게시
5. MCPB를 첨부한 GitHub Release 생성

필수 파일 누락, 이동한 태그, 중복 릴리스, 배포판과 태그 버전 불일치가 있으면 릴리스가 거부됩니다.
`v1.1.0rc1` 같은 사전 릴리스 태그는 GitHub에서도 사전 릴리스로 게시됩니다.
태그나 릴리스 생성에는 별도 승인이 필요합니다. 위 빌드 명령은 이를 생성하지 않습니다.
