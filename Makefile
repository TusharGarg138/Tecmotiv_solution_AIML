ifeq ($(OS),Windows_NT)
PYTHON ?= $(if $(wildcard .venv/Scripts/python.exe),.venv/Scripts/python.exe,python)
else
PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
endif
INPUT ?= future.csv
OUTPUT ?= pred.csv
IMAGE ?= imdx-early-warning
PORT ?= 8000
HOST ?= 0.0.0.0

.PHONY: help install audit run test predict api docker

help:
	@echo "Available targets:"
	@echo "  make install  Install pinned Python dependencies"
	@echo "  make audit    Audit data/train.csv"
	@echo "  make run      Audit, train, calibrate, and generate evidence"
	@echo "  make test     Run the test suite"
	@echo "  make predict  Generate $(OUTPUT) from $(INPUT)"
	@echo "  make api      Start/reuse the API and browser UI on port $(PORT)"
	@echo "  make docker   Build the Docker image $(IMAGE)"

install:
	$(PYTHON) -m pip install -r requirements.txt

audit:
	$(PYTHON) -m src.data_audit

run:
	$(PYTHON) -m src.data_audit
	$(PYTHON) -m src.train
	$(PYTHON) scripts/generate_submission_evidence.py
	$(PYTHON) scripts/export_browser_model.py

test:
	$(PYTHON) -m pytest -q

predict:
	$(PYTHON) -m src.predict "$(INPUT)" "$(OUTPUT)"

api:
	$(PYTHON) scripts/run_api.py --host "$(HOST)" --port "$(PORT)"

docker:
	@docker info >nul 2>&1 || (echo Docker is not running or Docker Desktop is not installed. & exit /b 1)
	docker build -t $(IMAGE) .
