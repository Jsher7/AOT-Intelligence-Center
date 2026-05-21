SHELL := /bin/bash
PROJ  := $(realpath $(dir $(lastword $(MAKEFILE_LIST))))
PY    := $(PROJ)/backend/venv/bin/python

.DEFAULT_GOAL := help
.PHONY: help run stop crawl reindex health logs

help:
	@printf "AOT Intelligence Center — make targets\n\n"
	@printf "  make run       Start backend (:8000) and frontend (:3000). Ctrl+C stops both.\n"
	@printf "  make stop      Kill anything bound to :8000 and :3000.\n"
	@printf "  make crawl     Re-crawl aot.edu.in into backend/data/crawled_pages (15-30 min).\n"
	@printf "  make reindex   Wipe ChromaDB and re-embed from existing JSONs (~1 min).\n"
	@printf "  make health    Curl http://localhost:8000/health.\n"
	@printf "\nOllama must be running before 'make run' (open the Ollama app or 'ollama serve').\n"

run:
	@$(PROJ)/scripts/dev.sh

stop:
	@lsof -ti:8000 2>/dev/null | xargs kill -9 2>/dev/null || true
	@lsof -ti:3000 2>/dev/null | xargs kill -9 2>/dev/null || true
	@echo "Stopped."

crawl:
	@cd $(PROJ)/backend && PYTHONPATH=. $(PY) ../scripts/initial_crawl.py

reindex:
	@cd $(PROJ)/backend && PYTHONPATH=. $(PY) ../scripts/reindex.py

health:
	@curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null \
	  || echo "Backend not running. Try: make run"
