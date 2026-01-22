"""
Tests for data file validation across all domains.
"""

import json
import os
import pytest
import yaml


class TestDataFiles:
    """Test suite for data file validation."""

    def test_retail_products_yaml_exists(self, domain_paths):
        """Test that Retail products.yaml exists."""
        retail_path = domain_paths.get("Retail")
        products_yaml = os.path.join(retail_path, "products.yaml")
        assert os.path.exists(products_yaml), "Retail/products.yaml not found"

    def test_retail_products_yaml_is_valid(self, domain_paths):
        """Test that Retail products.yaml is valid YAML."""
        retail_path = domain_paths.get("Retail")
        products_yaml = os.path.join(retail_path, "products.yaml")

        if os.path.exists(products_yaml):
            with open(products_yaml, "r") as f:
                try:
                    data = yaml.safe_load(f)
                    assert data is not None, "products.yaml is empty"
                except yaml.YAMLError as e:
                    pytest.fail(f"products.yaml is not valid YAML: {e}")

    def test_retail_products_db_exists(self, domain_paths):
        """Test that Retail products.db exists."""
        retail_path = domain_paths.get("Retail")
        products_db = os.path.join(retail_path, "products.db")
        assert os.path.exists(products_db), "Retail/products.db not found"

    def test_travel_data_files_json_exists(self, domain_paths):
        """Test that TravelGenAI data_files.json exists."""
        travel_path = domain_paths.get("TravelGenAI")
        data_files_json = os.path.join(travel_path, "data_files.json")
        assert os.path.exists(data_files_json), "TravelGenAI/data_files.json not found"

    def test_travel_data_files_json_is_valid(self, domain_paths):
        """Test that TravelGenAI data_files.json is valid JSON."""
        travel_path = domain_paths.get("TravelGenAI")
        data_files_json = os.path.join(travel_path, "data_files.json")

        if os.path.exists(data_files_json):
            with open(data_files_json, "r") as f:
                try:
                    data = json.load(f)
                    assert data is not None, "data_files.json is empty"
                except json.JSONDecodeError as e:
                    pytest.fail(f"data_files.json is not valid JSON: {e}")

    def test_travel_data_files_has_required_paths(self, domain_paths):
        """Test that TravelGenAI data_files.json has required file paths."""
        travel_path = domain_paths.get("TravelGenAI")
        data_files_json = os.path.join(travel_path, "data_files.json")

        if os.path.exists(data_files_json):
            with open(data_files_json, "r") as f:
                data = json.load(f)

            required_keys = ["interactionsFilePath", "itemsFilePath", "usersFilePath"]
            for key in required_keys:
                assert key in data, f"data_files.json missing {key}"
                assert data[key].startswith("s3://"), f"{key} should be an S3 path"

    def test_travel_ticketing_template_exists(self, domain_paths):
        """Test that TravelGenAI ticketing_template.txt exists."""
        travel_path = domain_paths.get("TravelGenAI")
        template_file = os.path.join(travel_path, "ticketing_template.txt")
        assert os.path.exists(template_file), "TravelGenAI/ticketing_template.txt not found"

    def test_travel_top50_json_exists(self, domain_paths):
        """Test that TravelGenAI top50inHK.json exists."""
        travel_path = domain_paths.get("TravelGenAI")
        top50_file = os.path.join(travel_path, "top50inHK.json")
        assert os.path.exists(top50_file), "TravelGenAI/top50inHK.json not found"

    def test_travel_top50_json_is_valid(self, domain_paths):
        """Test that TravelGenAI top50inHK.json is valid JSON."""
        travel_path = domain_paths.get("TravelGenAI")
        top50_file = os.path.join(travel_path, "top50inHK.json")

        if os.path.exists(top50_file):
            with open(top50_file, "r") as f:
                try:
                    data = json.load(f)
                    assert data is not None, "top50inHK.json is empty"
                except json.JSONDecodeError as e:
                    pytest.fail(f"top50inHK.json is not valid JSON: {e}")

    def test_retail_params_data_json_exists(self, domain_paths):
        """Test that Retail params_data.json exists."""
        retail_path = domain_paths.get("Retail")
        params_data = os.path.join(retail_path, "params_data.json")
        assert os.path.exists(params_data), "Retail/params_data.json not found"

    def test_news_params_data_json_exists(self, domain_paths):
        """Test that NewsPublishing params_data.json exists."""
        news_path = domain_paths.get("NewsPublishing")
        params_data = os.path.join(news_path, "params_data.json")
        assert os.path.exists(params_data), "NewsPublishing/params_data.json not found"

    def test_params_data_json_is_valid(self, domain_paths):
        """Test that params_data.json files are valid JSON."""
        domains_with_params_data = ["Retail", "NewsPublishing"]

        for domain in domains_with_params_data:
            domain_path = domain_paths.get(domain)
            params_data = os.path.join(domain_path, "params_data.json")

            if os.path.exists(params_data):
                with open(params_data, "r") as f:
                    try:
                        data = json.load(f)
                        assert data is not None, f"{domain}/params_data.json is empty"
                    except json.JSONDecodeError as e:
                        pytest.fail(f"{domain}/params_data.json is not valid JSON: {e}")


class TestImageDirectories:
    """Test suite for image directory validation."""

    def test_media_images_directory_exists(self, domain_paths):
        """Test that Media images directory exists."""
        media_path = domain_paths.get("Media")
        images_dir = os.path.join(media_path, "images")
        assert os.path.exists(images_dir), "Media/images directory not found"

    def test_retail_images_directory_exists(self, domain_paths):
        """Test that Retail images directory exists."""
        retail_path = domain_paths.get("Retail")
        images_dir = os.path.join(retail_path, "images")
        assert os.path.exists(images_dir), "Retail/images directory not found"

    def test_news_images_directory_exists(self, domain_paths):
        """Test that NewsPublishing Images directory exists."""
        news_path = domain_paths.get("NewsPublishing")
        images_dir = os.path.join(news_path, "Images")
        assert os.path.exists(images_dir), "NewsPublishing/Images directory not found"

    def test_travel_images_directory_exists(self, domain_paths):
        """Test that TravelGenAI images directory exists."""
        travel_path = domain_paths.get("TravelGenAI")
        images_dir = os.path.join(travel_path, "images")
        assert os.path.exists(images_dir), "TravelGenAI/images directory not found"


class TestNotebookFiles:
    """Test suite for Jupyter notebook file validation."""

    def test_media_notebooks_exist(self, domain_paths):
        """Test that Media domain has required notebooks."""
        media_path = domain_paths.get("Media")
        required_notebooks = [
            "Media_01_Data_Preparation.ipynb",
            "Media_02_Data_Import.ipynb",
            "Media_03_Training.ipynb",
            "Media_04_Inference.ipynb",
            "Media_06_Clean_Up.ipynb",
        ]

        for notebook in required_notebooks:
            notebook_path = os.path.join(media_path, notebook)
            assert os.path.exists(notebook_path), f"Media/{notebook} not found"

    def test_retail_notebooks_exist(self, domain_paths):
        """Test that Retail domain has required notebooks."""
        retail_path = domain_paths.get("Retail")
        required_notebooks = [
            "Retail_01_Data_Layer.ipynb",
            "Retail_02_Training_Layer.ipynb",
            "Retail_03_Inference_Layer.ipynb",
            "Retail_06_Clean_Up.ipynb",
        ]

        for notebook in required_notebooks:
            notebook_path = os.path.join(retail_path, notebook)
            assert os.path.exists(notebook_path), f"Retail/{notebook} not found"

    def test_news_notebooks_exist(self, domain_paths):
        """Test that NewsPublishing domain has required notebooks."""
        news_path = domain_paths.get("NewsPublishing")
        required_notebooks = [
            "News_01_Data_Layer.ipynb",
            "News_02_Training_Layer.ipynb",
            "News_03_Inference_Layer.ipynb",
            "News_04_Clean_Up.ipynb",
        ]

        for notebook in required_notebooks:
            notebook_path = os.path.join(news_path, notebook)
            assert os.path.exists(notebook_path), f"NewsPublishing/{notebook} not found"

    def test_travel_notebooks_exist(self, domain_paths):
        """Test that TravelGenAI domain has required notebooks."""
        travel_path = domain_paths.get("TravelGenAI")
        required_notebooks = [
            "Travel_01_Personalize_User_Segmentation.ipynb",
            "Travel_02_Generative_AI_Marketing_Campaign.ipynb",
            "Travel_03_Content_Moderation_Generative_AI.ipynb",
            "Travel_04_Clean_Up.ipynb",
        ]

        for notebook in required_notebooks:
            notebook_path = os.path.join(travel_path, notebook)
            assert os.path.exists(notebook_path), f"TravelGenAI/{notebook} not found"

    def test_notebooks_are_valid_json(self, domain_paths):
        """Test that notebook files are valid JSON (ipynb format)."""
        for domain, path in domain_paths.items():
            if os.path.exists(path):
                for filename in os.listdir(path):
                    if filename.endswith(".ipynb"):
                        notebook_path = os.path.join(path, filename)
                        with open(notebook_path, "r") as f:
                            try:
                                data = json.load(f)
                                assert "cells" in data, (
                                    f"{domain}/{filename} missing 'cells' key"
                                )
                            except json.JSONDecodeError as e:
                                pytest.fail(
                                    f"{domain}/{filename} is not valid JSON: {e}"
                                )
