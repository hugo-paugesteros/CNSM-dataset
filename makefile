PYTHON = venv/bin/python

BUILD_DIR = data/build

dataset: clean
	mkdir -p $(BUILD_DIR)

	$(MAKE) -C ../Admittances dataset
	cp -r ../Admittances/data/processed $(BUILD_DIR)/admittances

	$(MAKE) -C ../Recordings dataset
	cp -r ../Recordings/data/processed $(BUILD_DIR)/recordings

	$(MAKE) -C ../Mocap dataset
	cp -r ../Mocap/data/processed $(BUILD_DIR)/mocap

	cd $(BUILD_DIR) && zip -r ../dataset.zip .

# 	rm -rf $(BUILD_DIR)

clean:
	rm -rf data/*