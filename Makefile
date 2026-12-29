.PHONY: venv test batch folder ibkr

venv:
	python3 -m venv venv_stocks_screenshots
	./venv_stocks_screenshots/bin/python -m pip install --upgrade pip
	./venv_stocks_screenshots/bin/pip install numpy Pillow matplotlib jupyter

test:
	PYTHONPATH=src python3 bin/run/tos/scripts/replace_fields.py \
	"@configs/tos/test_config.jsonc"

batch:
	PYTHONPATH=src python3 bin/run/tos/scripts/replace_fields_batch.py \
	"@configs/tos/batch_config.jsonc"

# Create the demo/live/results folders for a given date, e.g. `make folder DATE=261228`.
folder:
	mkdir -p data/screenshots/tos/demo/$(DATE) data/screenshots/tos/live/$(DATE) data/screenshots/tos/results/$(DATE)_batch

# Remove the Account value from every IBKR demo screenshot.
ibkr:
	PYTHONPATH=src python3 bin/run/ibkr/scripts/ibkr_remove_account.py