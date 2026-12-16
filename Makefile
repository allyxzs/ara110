.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara110 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara110 demo

grafico:
	./bin/ara110 grafico assets/grafico.svg

serve:
	./bin/ara110 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara110 grafico /tmp/ara110-grafico-check.svg
	diff assets/grafico.svg /tmp/ara110-grafico-check.svg
	./bin/ara110 demo > /dev/null
	./bin/ara110 executar exemplo/playground.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
