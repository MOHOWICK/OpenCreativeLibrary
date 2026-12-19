.PHONY: makemigrations migrate mig backup

PYTHON := py
MANAGE := $(PYTHON) manage.py

makemigrations:
	$(MANAGE) makemigrations

migrate:
	$(MANAGE) migrate

mig: makemigrations migrate

backup:
	$(PYTHON) -c "import shutil, datetime; shutil.copy2('.data/db/ocl.sqlite3', f'.data/db/backup_{datetime.datetime.now():%Y%m%d_%H%M%S}.sqlite3')"