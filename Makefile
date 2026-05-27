.PHONY: help install install-frontend dev api frontend test test-verbose test-coverage lint format docker-up docker-down docker-logs docker-logs-all docker-build docker-stop docker-clean docker-ps clean reset-db reset-vector reset-all health docs docs-check upload-test chunk-preview chat-test skills-check env-check

PYTHON := python
PIP := pip
PYTEST := pytest
UVICORN := uvicorn
COMPOSE := docker compose

help: ## Show all available commands
	@echo RAG Chatbot - Available Commands
	@echo ==================================
	@echo   make install          Install Python dependencies
	@echo   make install-frontend Install frontend dependencies
	@echo   make dev              Run FastAPI with auto-reload
	@echo   make frontend         Run Next.js frontend dev server
	@echo   make api              Run FastAPI (production mode)
	@echo   make test             Run all tests
	@echo   make test-verbose     Run tests with extra detail
	@echo   make test-coverage    Run tests with coverage
	@echo   make lint             Run ruff linter
	@echo   make format           Run ruff formatter
	@echo   make docker-up        Start Docker Compose services
	@echo   make docker-down      Stop Docker Compose services
	@echo   make docker-build     Rebuild and start containers
	@echo   make docker-logs      Follow API container logs
	@echo   make docker-logs-all  Follow all container logs
	@echo   make docker-stop      Stop containers (keep data)
	@echo   make docker-clean     Stop and remove all data
	@echo   make docker-ps        Show running containers
	@echo   make health           Check API health
	@echo   make docs             List all documents
	@echo   make docs-check       Check ingestion status
	@echo   make upload-test      Upload sample PDF
	@echo   make chunk-preview    Preview chunk splitting
	@echo   make chat-test        Send test chat message
	@echo   make reset-db         Drop MongoDB database
	@echo   make reset-vector     Clear Qdrant vectors
	@echo   make reset-all        Full reset and restart
	@echo   make skills-check     Verify skills-lock.json
	@echo   make clean            Remove Python cache
	@echo   make env-check        Verify .env configuration

install: ## Install Python dependencies
	$(PIP) install -r requirements.txt

install-frontend: ## Install frontend dependencies
	cd frontend && npm install

frontend: ## Run Next.js frontend dev server
	cd frontend && npm run dev

frontend-build: ## Build Next.js frontend for production
	cd frontend && npm run build

dev: ## Run the FastAPI app locally with auto-reload
	$(UVICORN) app.main:app --reload --host 0.0.0.0 --port 8000

api: ## Run the FastAPI app locally (production mode)
	$(UVICORN) app.main:app --host 0.0.0.0 --port 8000

test: ## Run all tests
	$(PYTEST) tests/ -v

test-verbose: ## Run all tests with extra verbosity
	$(PYTEST) tests/ -vv --tb=long

test-coverage: ## Run tests with coverage report
	$(PYTEST) tests/ -v --cov=app --cov-report=term-missing

lint: ## Run ruff linter (install with: pip install ruff)
	ruff check app/ tests/

format: ## Run ruff formatter (install with: pip install ruff)
	ruff format app/ tests/

docker-up: ## Start all services with Docker Compose (detached)
	$(COMPOSE) up -d

docker-down: ## Stop all Docker Compose services
	$(COMPOSE) down

docker-build: ## Rebuild and start all services
	$(COMPOSE) up --build -d

docker-logs: ## Follow logs from the API container
	$(COMPOSE) logs -f api

docker-logs-all: ## Follow logs from all containers
	$(COMPOSE) logs -f

docker-stop: ## Stop containers without removing them
	$(COMPOSE) stop

docker-clean: ## Stop and remove containers, networks, volumes
	$(COMPOSE) down -v

docker-ps: ## Show running containers
	$(COMPOSE) ps

health: ## Check API health endpoint
	@curl -s http://localhost:8000/monitoring/health | python -m json.tool

docs: ## List all documents in the system
	@curl -s http://localhost:8000/documents | python -m json.tool

docs-check: ## Check document ingestion status
	@curl -s "http://localhost:8000/monitoring/ingestion-status" | python -m json.tool

upload-test: ## Upload the sample PDF for testing
	@echo "Uploading ALUR KERJA CS SELFIETIME.pdf..."
	@python -c "import requests; \
	f=open('data/uploads/ALUR KERJA CS SELFIETIME.pdf','rb'); \
	files={'file':('ALUR KERJA CS SELFIETIME.pdf',f,'application/pdf')}; \
	data={'user_id':'test_user','workspace_id':'test_workspace'}; \
	r=requests.post('http://localhost:8000/documents/upload',files=files,data=data); \
	print(r.status_code, r.json())"

chunk-preview: ## Run chunk preview on sample PDF with default settings
	@echo "Running chunk preview with chunk_size=1000, overlap=150..."
	@python -c "import requests; \
	f=open('data/uploads/ALUR KERJA CS SELFIETIME.pdf','rb'); \
	files={'file':('ALUR KERJA CS SELFIETIME.pdf',f,'application/pdf')}; \
	data={'chunk_size':'1000','chunk_overlap':'150'}; \
	r=requests.post('http://localhost:8000/chunk-preview',files=files,data=data); \
	d=r.json(); \
	print(f\"Chunks: {d['total_chunks']} | Size: {d['chunk_size']} | Overlap: {d['chunk_overlap']}\")"

chat-test: ## Send a test chat message
	@echo "Sending chat query..."
	@python -c "import requests,json; \
	payload={'user_id':'test_user','workspace_id':'test_workspace','query':'Apa isi dokumen ini?','document_ids':None}; \
	r=requests.post('http://localhost:8000/chat',json=payload); \
	print(json.dumps(r.json(), indent=2, ensure_ascii=False))"

reset-db: ## Reset MongoDB data (WARNING: deletes all documents!)
	@echo "Resetting MongoDB..."
	@python -c "import asyncio; from motor.motor_asyncio import AsyncIOMotorClient; \
	client = AsyncIOMotorClient('mongodb://localhost:27017'); \
	async def reset(): await client.drop_database('rag_chatbot'); print('MongoDB dropped.'); \
	asyncio.get_event_loop().run_until_complete(reset())"

reset-vector: ## Reset Qdrant collection (WARNING: deletes all vectors!)
	@echo "Resetting Qdrant collection..."
	@python -c "import requests; \
	r=requests.post('http://localhost:6333/collections/rag_documents/delete', json={'points_selector': {'points': []}}); \
	print('Qdrant collection reset.' if r.status_code < 400 else f'Error: {r.text}')"

reset-all: docker-clean docker-up ## Full reset: wipe all data and restart
	@echo "Full reset complete. Services restarted."

skills-check: ## Verify skills-lock.json integrity
	@echo "Checking skills-lock.json..."
	@python -c "import json,hashlib; \
	data=json.load(open('skills-lock.json')); \
	print(f\"Version: {data['version']}\"); \
	print(f\"Skills installed: {list(data['skills'].keys())}\")"

clean: ## Remove Python cache files and temp files
	@python -c "import shutil, glob, os; \
	[shutil.rmtree(p) for p in glob.glob('**/__pycache__', recursive=True) if os.path.isdir(p)]; \
	[os.remove(p) for p in glob.glob('**/*.pyc', recursive=True)]; \
	[os.remove(p) for p in glob.glob('**/*.pyo', recursive=True)]; \
	print('Cleaned cache files.')"

env-check: ## Verify .env file exists and has required keys
	@echo "Checking environment..."
	@python -c "import os; \
	assert os.path.exists('.env'), 'Missing .env file!'; \
	from app.core.config import get_settings; \
	s=get_settings(); \
	assert s.openai_api_key, 'Missing OPENAI_API_KEY!'; \
	print('Environment OK. OPENAI_API_KEY present.')"
