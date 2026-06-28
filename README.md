# AI Memory Service (AMS)

## Overview
AI Memory Service (AMS) is a production-ready microservice designed to provide persistent memory for Open WebUI and future AI agents.

## Directory Structure
- app/: Contains the main application code.
- tests/: Contains the unit and integration tests.
- docker/: Contains the Dockerfile.
- config/: Contains configuration files.
- requirements.txt: Lists all the Python dependencies.
- compose.yml: Defines the Docker Compose configuration.

## Development
To start the service locally, run:
docker-compose up --build

## Testing
To run the tests, execute:
docker-compose exec web pytest
