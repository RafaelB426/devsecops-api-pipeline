<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
<div align="center">

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![GitHub Actions](https://img.shields.io/badge/github%20actions-%232671E8.svg?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/features/actions)
[![Trivy](https://img.shields.io/badge/Security-Trivy-blue?style=for-the-badge&logo=aquasecurity)](https://github.com/aquasecurity/trivy)

</div>

<br />
<div align="center">
  <h2 align="center">DevSecOps Telemetry API & CI Pipeline</h2>

  <p align="center">
    A small FastAPI service that validates service telemetry, stores it in PostgreSQL, and reports error rates and latency. An API key protects the data, with tests and security scans running in CI.
    <br />
    <a href="#about-the-project"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <a href="#getting-started">Getting Started</a>
    ·
    <a href="#usage">Usage Examples</a>
    ·
    <a href="#roadmap">Roadmap</a>
  </p>
</div>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->
## About The Project

There are many API starter templates available on GitHub; however, most focus strictly on application code while treating security, container hardening, and CI/CD validation as afterthoughts. This repository was built to demonstrate an end-to-end DevSecOps engineering lifecycle.

Here's why:
* **Shift-Left Security:** CI runs Bandit on the application code and Trivy on the container image. Bandit findings fail the build; Trivy currently only reports its findings.
* **Least-Privilege Isolation:** The container runs as an unprivileged user instead of root, which limits what an attacker could do after compromising the app.
* **Pinned Direct Dependencies:** Direct Python dependencies use exact versions. Indirect dependencies and the base image are not locked yet, so builds are not fully reproducible.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### Built With

* [![Python](https://img.shields.io/badge/Python_3.11-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
* [![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
* [![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
* [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
* [![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
* [![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
* [![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat&logo=github-actions&logoColor=white)](https://github.com/features/actions)
* [![Bandit](https://img.shields.io/badge/Bandit_SAST-000000?style=flat)](https://bandit.readthedocs.io/)
* [![Trivy](https://img.shields.io/badge/Trivy_Scanner-1904DA?style=flat&logo=aquasecurity&logoColor=white)](https://trivy.dev/)
* [![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)](https://docs.pytest.org/)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- GETTING STARTED -->
## Getting Started

### Prerequisites

* Docker Desktop installed and running
* Git

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/RafaelB426/devsecops-api-pipeline.git
   cd devsecops-api-pipeline
   ```

2. Start PostgreSQL. Replace `change-me` with your own password here and in step 3:
   ```bash
   docker network create telemetry
   docker run -d --name telemetry-db --network telemetry \
     -e POSTGRES_USER=telemetry -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=telemetry \
     postgres:17-alpine
   ```

3. Build the image, create the tables, and start the API. This generates a random API key, which later commands read from your terminal session:
   ```bash
   export API_KEY=$(openssl rand -hex 32)
   export DATABASE_URL=postgresql+psycopg://telemetry:change-me@telemetry-db:5432/telemetry
   docker build -t devsecops-telemetry-api .
   docker run --rm --network telemetry -e DATABASE_URL devsecops-telemetry-api alembic upgrade head
   docker run -d --name telemetry-service --network telemetry -e DATABASE_URL -e API_KEY \
     -p 8000:8000 devsecops-telemetry-api
   ```

The commands use Bash syntax, so on Windows run them in Git Bash. The database has no volume, so its data is lost when the container is removed.

### Running the Tests

The tests need PostgreSQL. They delete rows, so they only run against a database whose name ends in `_test`. With Python 3.11 and a virtual environment activated:

```bash
docker run -d --name telemetry-test-db -p 127.0.0.1:55432:5432 \
  -e POSTGRES_USER=telemetry -e POSTGRES_PASSWORD=localtest -e POSTGRES_DB=telemetry_test \
  postgres:17-alpine
export TEST_DATABASE_URL=postgresql+psycopg://telemetry:localtest@127.0.0.1:55432/telemetry_test
pip install -r requirements.txt
pytest tests/
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- USAGE EXAMPLES -->
## Usage

Every endpoint except the health check needs the API key in an `X-API-Key` header. A missing or wrong key returns `401`. The app will not start unless `API_KEY` has at least 32 characters.

There is one shared key for all clients, and the app does not provide HTTPS itself. Put it behind HTTPS before using it over a network, or the key can be intercepted.

### 1. Health Check Route
```bash
curl -X GET http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "uptime": "operational"
}
```

### 2. Save an Event
```bash
curl -X POST http://localhost:8000/api/v1/telemetry \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"service_name": "auth-engine", "environment": "production", "status_code": 500, "latency_ms": 120}'
```

Response (`201`):
```json
{
  "id": 1,
  "service_name": "auth-engine",
  "environment": "production",
  "status_code": 500,
  "latency_ms": 120,
  "created_at": "2026-01-01T12:00:00Z"
}
```

All four fields are required, and unknown fields are rejected. Spaces around `service_name` are removed. Invalid input returns `422`.

### 3. List Events
```bash
curl -H "X-API-Key: $API_KEY" \
  "http://localhost:8000/api/v1/telemetry?service_name=auth-engine&limit=10"
```

Returns the newest events first. Optional filters: `service_name`, `environment`, `status_code`, `since` (inclusive) and `until` (exclusive). Times need a time zone, such as `2026-01-01T12:00:00Z`. Use `limit` (1 to 100, default 50) and `offset` for paging.

### 4. Error Rate and Latency Summary
```bash
curl -H "X-API-Key: $API_KEY" \
  "http://localhost:8000/api/v1/telemetry/summary?environment=production"
```

Response:
```json
{
  "total_events": 1,
  "error_count": 1,
  "error_rate": 1.0,
  "avg_latency_ms": 120.0,
  "p95_latency_ms": 120.0
}
```

An error is a `status_code` of 500 or higher. The summary accepts the same filters as the list, without paging. With no matching events, the rate and latency values are `null`.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- ROADMAP -->
## Roadmap

- [x] Configure FastAPI telemetry validation service
- [x] Add automated unit test suite with Pytest
- [x] Implement hardened non-root `Dockerfile` with layer caching
- [x] Add GitHub Actions pipeline for automated Pytest and Bandit SAST
- [x] Integrate Trivy container vulnerability scanner into CI (report only)
- [x] Store events in PostgreSQL, with filters and a summary
- [x] Add API key authentication and stricter validation
- [ ] Fail CI on fixable HIGH and CRITICAL Trivy findings
- [ ] Add Dependabot automated vulnerability PRs
- [ ] Configure Terraform templates for AWS ECS deployment

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTRIBUTING -->
## Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'feat: add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- LICENSE -->
## License

No license has been added yet.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTACT -->
## Contact

Rafael - [GitHub Profile](https://github.com/RafaelB426)
Email: rflbenito2006@gmail.com

Project Link: [https://github.com/RafaelB426/devsecops-api-pipeline](https://github.com/RafaelB426/devsecops-api-pipeline)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- ACKNOWLEDGMENTS -->
## Acknowledgments

* [Best-README-Template](https://github.com/othneildrew/Best-README-Template)
* [FastAPI Documentation](https://fastapi.tiangolo.com/)
* [Aqua Security Trivy](https://github.com/aquasecurity/trivy)
* [PyCQA Bandit](https://github.com/PyCQA/bandit)
* [Img Shields](https://shields.io)

<p align="right">(<a href="#readme-top">back to top</a>)</p>
