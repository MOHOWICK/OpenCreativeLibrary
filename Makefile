.PHONY: makemigrations migrate mig dev messages compilemessages backup

PYTHON := py
MANAGE := $(PYTHON) manage.py
LANG ?= ru

makemigrations:
	$(MANAGE) makemigrations

migrate:
	$(MANAGE) migrate

mig: makemigrations migrate

dev:
	$(MANAGE) runserver

messages:
	$(MANAGE) makemessages -l $(LANG) \
		--ignore="*venv*" \
		--ignore="*env*" \
		--ignore="*.data*" \
		--ignore="*staticfiles*" \
		--ignore="*node_modules*"

compilemessages:
	$(MANAGE) compilemessages --ignore=.venv --ignore=venv --ignore=.data --ignore=staticfiles

backup:
	$(PYTHON) -c "import shutil, datetime; shutil.copy2('.data/db/db.sqlite3', f'.data/db/backup_{datetime.datetime.now():%Y%m%d_%H%M%S}.sqlite3')"