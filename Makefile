SPARK_IMAGE := apache/spark:latest
PROJECT_LOCAL_DIR := $(shell pwd)
PROJECT_CONTAINER_DIR := /app
SCRIPT := gh_graph.py
LOCAL_PY := python3.10

.PHONY: deps
deps:
	$(LOCAL_PY) -m pip install --upgrade pip
	$(LOCAL_PY) -m pip install -r requirements.txt

.PHONY: run
run: deps
	docker run -it --rm \
		-v $(PROJECT_LOCAL_DIR):$(PROJECT_CONTAINER_DIR) \
		$(SPARK_IMAGE) \
		/opt/spark/bin/spark-submit $(PROJECT_CONTAINER_DIR)/$(SCRIPT)

.PHONY: download_data
download_data:
	./download_data.sh

.PHONY: plot
plot: deps
	$(LOCAL_PY) plot.py
