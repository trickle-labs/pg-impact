PYTHON ?= python3

.PHONY: demo test test-pg fixture
demo:
	$(PYTHON) -m reference.model

test:
	$(PYTHON) -m unittest discover -s tests -v

test-pg:
	PGIMPACT_PG=1 $(PYTHON) -m unittest discover -s tests -v

fixture:
	@$(PYTHON) -m reference.model --fixture
