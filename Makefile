.PHONY: venv test batch folder

venv:
	python3 -m venv venv_stocks_screenshots
	./venv_stocks_screenshots/bin/python -m pip install --upgrade pip
	./venv_stocks_screenshots/bin/pip install numpy Pillow matplotlib jupyter

test:
	PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/replace_fields.py \
	"@configs/test_config.jsonc"

batch:
	PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/replace_fields_batch.py \
	"@configs/batch_config.jsonc"

# Create the demo/live/results folders for a given date, e.g. `make folder DATE=261228`.
folder:
	mkdir -p data/screenshots/demo/$(DATE) data/screenshots/live/$(DATE) data/screenshots/results/$(DATE)_batch