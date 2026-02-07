.PHONY: build-base build-app up down test test-up test-down

build-base:
	./docker/build.sh

build-app: build-base
	docker build -t restaurant-api:latest .

up:
	docker compose up -d

down:
	docker compose down

test-up:
	docker compose -f docker-compose.test.yml up -d

test-down:
	docker compose -f docker-compose.test.yml down

test: test-up
	sleep 5
	docker compose -f docker-compose.test.yml exec api-test python -m pytest -s tests tests
	docker compose -f docker-compose.test.yml down