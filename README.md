# Smart Task Router

Smart Task Router is a lightweight, asynchronous Python application designed for autonomous task routing, workflow orchestration, and automated message distribution. Featuring native Telegram bot integration and a modular agent architecture, the project is fully containerized and optimized for seamless cloud deployment.

## Problem Statement

The idea of creating this AI agent emerged during the process of handling client requests for repairs and improvements in a newly built residential complex consisting of three blocks.

After the construction is completed, apartment owners accept their units and contact the developer’s representatives regarding any necessary work. These requests are often made “on the go”: a client meets a company representative somewhere in the complex and reports issues discovered during living in the apartment or during the final inspection before receiving the keys. Sometimes messages are sent through messengers to the wrong manager, who then forwards them to the coordinator — the employee responsible for processing the requests.

The coordinator is rarely in the office and records the incoming requests using mobile notes. He identifies the types of work required, determines which specialists are needed, and once a day sends a compiled list to the site supervisor, who then distributes the tasks among the workers. Because everything happens in a rush, some requests get forgotten and never make it into the notes. When a specialist arrives at the site, he needs to be given an up-to-date list of tasks, and after completing them, he must update their status or add details. Managing tasks through simple notes makes the entire workflow inconvenient and chaotic.

How does the AI agent solve this? It allows users to create entries and receive task lists as easily as telling an assistant, “Write down this and that for apartment so-and-so.” The agent automatically determines which specialist is needed, splits long user messages into individual tasks, and saves them to a database. In this case, MongoDB is used.

When asked to show tasks for a particular specialist or apartment, the agent queries the database, applies the necessary filters, and provides the relevant information. Each task is assigned a simple numeric identifier, so the user does not need to reference the complex MongoDB ObjectId.

Communication with the agent can be carried out through a standalone mobile application, but for faster implementation, the Smart Task Router will integrate with a Telegram bot. The built-in speech-to-text function in Telegram makes submitting requests even easier.

**This simple yet powerful innovation significantly streamlines the processing, storage, and tracking of requests, as well as the creation of reports on completed work.**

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

