install:
	pip install mypy
	pip install flake8

run:
	python3 main.py $(ARG)

debug:
	python3 -m pdb main.py $(ARG)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache

lint:
	flake8 .
	 mypy . --warn-return-any \
	--warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs \
	--check-untyped-defs
