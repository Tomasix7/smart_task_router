# Smart Task Router

Smart Task Router is a lightweight, asynchronous Python application designed for autonomous task routing, workflow orchestration, and automated message distribution. Featuring native Telegram bot integration and a modular agent architecture, the project is fully containerized and optimized for seamless cloud deployment.

## Key Features

- **Dynamic Task Routing:** Intelligent event-driven routing logic to distribute tasks across microservices or agent endpoints.
- **Telegram Bot Integration:** Built-in conversational interface for real-time workflow control, monitoring, and instant notifications.
- **Modular Agent Architecture:** Extensible and decoupled codebase allowing easy integration of custom automation rules, databases, or ML components.
- **Production-Ready Containerization:** Includes standard Docker and Docker Compose configurations for isolated local development and reliable staging.
- **Cloud Deployment Support:** Pre-configured for Heroku environments using native runtime manifests.
- **Automated Testing:** Dedicated test suites ready for CI/CD pipeline integration to ensure code reliability.

## Architecture & Technical Highlights

- **Backend Core:** Python 3 with asynchronous programming patterns (`asyncio`).
- **Bot Interface:** Event-driven Telegram Bot API integration (`telegram_bot.py`).
- **DevOps & Infrastructure:** Docker, Docker Compose, Heroku (`Procfile`, `heroku.yml`).
- **Quality Assurance:** Unit and integration testing (`pytest` ready).

### Repository Structure (Selected)

- `agent.py` — Core task-routing and agent logic.
- `agent_helper.py` — Utility functions and helper methods for agent state management.
- `telegram_bot.py` — Main Telegram bot daemon and message handlers.
- `ex_telegram_bot.py` / `exBotButton.py` — Reference implementations and UI examples.
- `Dockerfile` / `docker-compose.yml` — Multi-stage container definitions.
- `Procfile` / `heroku.yml` — Cloud platform deployment manifests.
- `test_root_agent.py` / `debug_test.py` — Test cases and debugging scripts.

## Quick Start

### Local Development (with Docker)

1. **Build the Docker image:**

```bash
docker build -t smart-task-router .
```
2. **Launch the application via Docker Compose:**

```bash
docker-compose up --build
```

## Local Development (Bare Metal)

1. **Set up a virtual environment and install dependencies:**

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Run the main service:**

```bash
python telegram_bot.py
```

# Deployment

## Heroku Deployment (Git CLI)

1. **Log in and provision a new application:**

```bash
heroku login
heroku create your-app-name
```

2. **Deploy the repository:**

```bash
git push heroku main
```

3. **Set the required environment variables:**

```bash
heroku config:set TELEGRAM_TOKEN=your_secret_token
```

## Testing

**Execute the test suite using pytest to verify the routing logic:**

```bash
pytest -q
```

## License & Contact

- License: MIT License
- Contact: Open an issue in this repository or contact the maintainer via GitHub profile.

