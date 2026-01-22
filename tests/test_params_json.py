"""
Tests for params.json schema validation across all domains.
"""

import json
import os
import pytest
from jsonschema import validate, ValidationError


PERSONALIZE_SCHEMA_BASE = {
    "type": "object",
    "required": ["datasetGroup", "datasets"],
    "properties": {
        "datasetGroup": {
            "type": "object",
            "required": ["serviceConfig"],
            "properties": {
                "serviceConfig": {
                    "type": "object",
                    "required": ["name"],
                    "properties": {
                        "name": {"type": "string"},
                        "domain": {"type": "string"},
                    },
                }
            },
        },
        "datasets": {
            "type": "object",
            "properties": {
                "interactions": {"type": "object"},
                "items": {"type": "object"},
                "users": {"type": "object"},
            },
        },
        "recommenders": {"type": "array"},
        "solutions": {"type": "array"},
        "eventTracker": {"type": "object"},
        "filters": {"type": "array"},
    },
}

DATASET_SCHEMA = {
    "type": "object",
    "required": ["dataset", "schema"],
    "properties": {
        "dataset": {
            "type": "object",
            "required": ["serviceConfig"],
            "properties": {
                "serviceConfig": {
                    "type": "object",
                    "required": ["name"],
                    "properties": {"name": {"type": "string"}},
                }
            },
        },
        "schema": {
            "type": "object",
            "required": ["serviceConfig"],
            "properties": {
                "serviceConfig": {
                    "type": "object",
                    "required": ["name", "schema"],
                    "properties": {
                        "name": {"type": "string"},
                        "domain": {"type": "string"},
                        "schema": {"type": "object"},
                    },
                }
            },
        },
    },
}

AVRO_SCHEMA = {
    "type": "object",
    "required": ["type", "name", "namespace", "fields"],
    "properties": {
        "type": {"type": "string", "const": "record"},
        "name": {"type": "string"},
        "namespace": {"type": "string"},
        "fields": {"type": "array", "minItems": 1},
        "version": {"type": "string"},
    },
}


class TestParamsJsonFiles:
    """Test suite for params.json file validation."""

    def test_params_json_files_exist(self, params_json_paths):
        """Test that params.json exists in all domain directories."""
        for domain, path in params_json_paths.items():
            assert os.path.exists(path), f"params.json not found in {domain} directory"

    def test_params_json_is_valid_json(self, params_json_paths):
        """Test that params.json files are valid JSON."""
        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                try:
                    data = json.load(f)
                    assert data is not None, f"{domain}/params.json is empty"
                except json.JSONDecodeError as e:
                    pytest.fail(f"{domain}/params.json is not valid JSON: {e}")

    def test_params_json_has_dataset_group(self, params_json_paths):
        """Test that params.json files have datasetGroup section."""
        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)
            assert "datasetGroup" in data, f"{domain}/params.json missing datasetGroup"

    def test_params_json_has_datasets(self, params_json_paths):
        """Test that params.json files have datasets section."""
        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)
            assert "datasets" in data, f"{domain}/params.json missing datasets"

    def test_params_json_has_interactions_dataset(self, params_json_paths):
        """Test that params.json files have interactions dataset."""
        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)
            datasets = data.get("datasets", {})
            assert "interactions" in datasets, (
                f"{domain}/params.json missing interactions dataset"
            )

    def test_params_json_validates_against_base_schema(self, params_json_paths):
        """Test that params.json files validate against base schema."""
        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)
            try:
                validate(instance=data, schema=PERSONALIZE_SCHEMA_BASE)
            except ValidationError as e:
                pytest.fail(f"{domain}/params.json schema validation failed: {e.message}")

    def test_dataset_group_has_name(self, params_json_paths):
        """Test that datasetGroup has a name."""
        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)
            dataset_group = data.get("datasetGroup", {})
            service_config = dataset_group.get("serviceConfig", {})
            assert "name" in service_config, (
                f"{domain}/params.json datasetGroup missing name"
            )
            assert len(service_config["name"]) > 0, (
                f"{domain}/params.json datasetGroup name is empty"
            )

    def test_interactions_schema_has_required_fields(self, params_json_paths):
        """Test that interactions schema has required fields."""
        required_fields = ["USER_ID", "ITEM_ID", "TIMESTAMP"]

        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)

            interactions = data.get("datasets", {}).get("interactions", {})
            schema_config = interactions.get("schema", {}).get("serviceConfig", {})
            schema = schema_config.get("schema", {})
            fields = schema.get("fields", [])

            field_names = [f.get("name") for f in fields]

            for required_field in required_fields:
                assert required_field in field_names, (
                    f"{domain}/params.json interactions schema missing {required_field}"
                )

    def test_avro_schema_structure(self, params_json_paths):
        """Test that Avro schemas have correct structure."""
        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)

            datasets = data.get("datasets", {})
            for dataset_name, dataset_config in datasets.items():
                schema_config = dataset_config.get("schema", {}).get("serviceConfig", {})
                avro_schema = schema_config.get("schema", {})

                if avro_schema:
                    try:
                        validate(instance=avro_schema, schema=AVRO_SCHEMA)
                    except ValidationError as e:
                        pytest.fail(
                            f"{domain}/params.json {dataset_name} Avro schema invalid: {e.message}"
                        )

    def test_avro_namespace_is_personalize(self, params_json_paths):
        """Test that Avro schemas use Personalize namespace."""
        expected_namespace = "com.amazonaws.personalize.schema"

        for domain, path in params_json_paths.items():
            with open(path, "r") as f:
                data = json.load(f)

            datasets = data.get("datasets", {})
            for dataset_name, dataset_config in datasets.items():
                schema_config = dataset_config.get("schema", {}).get("serviceConfig", {})
                avro_schema = schema_config.get("schema", {})

                if avro_schema:
                    namespace = avro_schema.get("namespace", "")
                    assert namespace == expected_namespace, (
                        f"{domain}/params.json {dataset_name} schema has wrong namespace"
                    )


class TestMediaParamsJson:
    """Test suite specific to Media domain params.json."""

    @pytest.fixture
    def media_params(self, params_json_paths):
        """Load Media params.json."""
        path = params_json_paths.get("Media")
        if path and os.path.exists(path):
            with open(path, "r") as f:
                return json.load(f)
        return None

    def test_media_domain_is_video_on_demand(self, media_params):
        """Test that Media domain is VIDEO_ON_DEMAND."""
        if media_params is None:
            pytest.skip("Media params.json not found")

        dataset_group = media_params.get("datasetGroup", {})
        service_config = dataset_group.get("serviceConfig", {})
        assert service_config.get("domain") == "VIDEO_ON_DEMAND", (
            "Media domain should be VIDEO_ON_DEMAND"
        )

    def test_media_has_recommenders(self, media_params):
        """Test that Media has recommenders defined."""
        if media_params is None:
            pytest.skip("Media params.json not found")

        recommenders = media_params.get("recommenders", [])
        assert len(recommenders) > 0, "Media should have recommenders"

    def test_media_has_vod_recipes(self, media_params):
        """Test that Media uses VOD recipes."""
        if media_params is None:
            pytest.skip("Media params.json not found")

        recommenders = media_params.get("recommenders", [])
        recipe_arns = [r.get("serviceConfig", {}).get("recipeArn", "") for r in recommenders]

        vod_recipes = [arn for arn in recipe_arns if "aws-vod" in arn]
        assert len(vod_recipes) > 0, "Media should use aws-vod recipes"

    def test_media_items_has_genres(self, media_params):
        """Test that Media items schema has GENRES field."""
        if media_params is None:
            pytest.skip("Media params.json not found")

        items = media_params.get("datasets", {}).get("items", {})
        schema = items.get("schema", {}).get("serviceConfig", {}).get("schema", {})
        fields = schema.get("fields", [])
        field_names = [f.get("name") for f in fields]

        assert "GENRES" in field_names, "Media items should have GENRES field"


class TestRetailParamsJson:
    """Test suite specific to Retail domain params.json."""

    @pytest.fixture
    def retail_params(self, params_json_paths):
        """Load Retail params.json."""
        path = params_json_paths.get("Retail")
        if path and os.path.exists(path):
            with open(path, "r") as f:
                return json.load(f)
        return None

    def test_retail_domain_is_ecommerce(self, retail_params):
        """Test that Retail domain is ECOMMERCE."""
        if retail_params is None:
            pytest.skip("Retail params.json not found")

        dataset_group = retail_params.get("datasetGroup", {})
        service_config = dataset_group.get("serviceConfig", {})
        assert service_config.get("domain") == "ECOMMERCE", (
            "Retail domain should be ECOMMERCE"
        )

    def test_retail_has_recommenders(self, retail_params):
        """Test that Retail has recommenders defined."""
        if retail_params is None:
            pytest.skip("Retail params.json not found")

        recommenders = retail_params.get("recommenders", [])
        assert len(recommenders) > 0, "Retail should have recommenders"

    def test_retail_has_ecomm_recipes(self, retail_params):
        """Test that Retail uses ecomm recipes."""
        if retail_params is None:
            pytest.skip("Retail params.json not found")

        recommenders = retail_params.get("recommenders", [])
        recipe_arns = [r.get("serviceConfig", {}).get("recipeArn", "") for r in recommenders]

        ecomm_recipes = [arn for arn in recipe_arns if "aws-ecomm" in arn]
        assert len(ecomm_recipes) > 0, "Retail should use aws-ecomm recipes"

    def test_retail_items_has_price(self, retail_params):
        """Test that Retail items schema has PRICE field."""
        if retail_params is None:
            pytest.skip("Retail params.json not found")

        items = retail_params.get("datasets", {}).get("items", {})
        schema = items.get("schema", {}).get("serviceConfig", {}).get("schema", {})
        fields = schema.get("fields", [])
        field_names = [f.get("name") for f in fields]

        assert "PRICE" in field_names, "Retail items should have PRICE field"


class TestNewsParamsJson:
    """Test suite specific to NewsPublishing domain params.json."""

    @pytest.fixture
    def news_params(self, params_json_paths):
        """Load NewsPublishing params.json."""
        path = params_json_paths.get("NewsPublishing")
        if path and os.path.exists(path):
            with open(path, "r") as f:
                return json.load(f)
        return None

    def test_news_has_solutions(self, news_params):
        """Test that NewsPublishing has solutions defined."""
        if news_params is None:
            pytest.skip("NewsPublishing params.json not found")

        solutions = news_params.get("solutions", [])
        assert len(solutions) > 0, "NewsPublishing should have solutions"

    def test_news_has_event_tracker(self, news_params):
        """Test that NewsPublishing has event tracker defined."""
        if news_params is None:
            pytest.skip("NewsPublishing params.json not found")

        event_tracker = news_params.get("eventTracker", {})
        assert len(event_tracker) > 0, "NewsPublishing should have eventTracker"

    def test_news_has_filters(self, news_params):
        """Test that NewsPublishing has filters defined."""
        if news_params is None:
            pytest.skip("NewsPublishing params.json not found")

        filters = news_params.get("filters", [])
        assert len(filters) > 0, "NewsPublishing should have filters"

    def test_news_items_has_article_genre(self, news_params):
        """Test that NewsPublishing items schema has ARTICLE_GENRE field."""
        if news_params is None:
            pytest.skip("NewsPublishing params.json not found")

        items = news_params.get("datasets", {}).get("items", {})
        schema = items.get("schema", {}).get("serviceConfig", {}).get("schema", {})
        fields = schema.get("fields", [])
        field_names = [f.get("name") for f in fields]

        assert "ARTICLE_GENRE" in field_names, "NewsPublishing items should have ARTICLE_GENRE"


class TestTravelParamsJson:
    """Test suite specific to TravelGenAI domain params.json."""

    @pytest.fixture
    def travel_params(self, params_json_paths):
        """Load TravelGenAI params.json."""
        path = params_json_paths.get("TravelGenAI")
        if path and os.path.exists(path):
            with open(path, "r") as f:
                return json.load(f)
        return None

    def test_travel_has_solutions(self, travel_params):
        """Test that TravelGenAI has solutions defined."""
        if travel_params is None:
            pytest.skip("TravelGenAI params.json not found")

        solutions = travel_params.get("solutions", [])
        assert len(solutions) > 0, "TravelGenAI should have solutions"

    def test_travel_uses_item_affinity_recipe(self, travel_params):
        """Test that TravelGenAI uses item-affinity recipe."""
        if travel_params is None:
            pytest.skip("TravelGenAI params.json not found")

        solutions = travel_params.get("solutions", [])
        recipe_arns = [s.get("serviceConfig", {}).get("recipeArn", "") for s in solutions]

        item_affinity = [arn for arn in recipe_arns if "item-affinity" in arn]
        assert len(item_affinity) > 0, "TravelGenAI should use aws-item-affinity recipe"

    def test_travel_items_has_destination(self, travel_params):
        """Test that TravelGenAI items schema has DST_CITY field."""
        if travel_params is None:
            pytest.skip("TravelGenAI params.json not found")

        items = travel_params.get("datasets", {}).get("items", {})
        schema = items.get("schema", {}).get("serviceConfig", {}).get("schema", {})
        fields = schema.get("fields", [])
        field_names = [f.get("name") for f in fields]

        assert "DST_CITY" in field_names, "TravelGenAI items should have DST_CITY field"

    def test_travel_has_all_three_datasets(self, travel_params):
        """Test that TravelGenAI has interactions, items, and users datasets."""
        if travel_params is None:
            pytest.skip("TravelGenAI params.json not found")

        datasets = travel_params.get("datasets", {})
        assert "interactions" in datasets, "TravelGenAI should have interactions dataset"
        assert "items" in datasets, "TravelGenAI should have items dataset"
        assert "users" in datasets, "TravelGenAI should have users dataset"
