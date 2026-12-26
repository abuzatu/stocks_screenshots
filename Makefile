.PHONY: venv test

venv:
	python3 -m venv venv_stocks_screenshots
	./venv_stocks_screenshots/bin/python -m pip install --upgrade pip
	./venv_stocks_screenshots/bin/pip install numpy Pillow matplotlib jupyter

test:
	PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/replace_fields.py \
	"data/screenshots/demo/IMG_9414.PNG" \
	"@data/layout/test_config.jsonc" \
	"data/screenshots/results/261226Test01.png"