"""
Tests for repository structure validation.
"""

import os


class TestRepositoryStructure:
    """Test suite for repository structure validation."""

    def test_repo_root_exists(self, repo_root):
        """Test that repository root exists."""
        assert os.path.exists(repo_root), "Repository root not found"

    def test_all_domain_directories_exist(self, domain_paths):
        """Test that all domain directories exist."""
        for domain, path in domain_paths.items():
            assert os.path.exists(path), f"Domain directory {domain} not found"
            assert os.path.isdir(path), f"{domain} should be a directory"

    def test_cloudformation_template_exists(self, cloudformation_template_path):
        """Test that main CloudFormation template exists."""
        assert os.path.exists(cloudformation_template_path), (
            "PersonalizeIDPretrained.yaml not found"
        )

    def test_readme_exists_in_root(self, repo_root):
        """Test that README.md exists in repository root."""
        readme_path = os.path.join(repo_root, "README.md")
        assert os.path.exists(readme_path), "README.md not found in repository root"

    def test_readme_exists_in_domains(self, domain_paths):
        """Test that README.md exists in each domain directory."""
        for domain, path in domain_paths.items():
            readme_path = os.path.join(path, "README.md")
            assert os.path.exists(readme_path), f"README.md not found in {domain}"

    def test_license_file_exists(self, repo_root):
        """Test that LICENSE file exists."""
        license_path = os.path.join(repo_root, "LICENSE")
        assert os.path.exists(license_path), "LICENSE file not found"

    def test_contributing_file_exists(self, repo_root):
        """Test that CONTRIBUTING.md file exists."""
        contributing_path = os.path.join(repo_root, "CONTRIBUTING.md")
        assert os.path.exists(contributing_path), "CONTRIBUTING.md not found"

    def test_code_of_conduct_exists(self, repo_root):
        """Test that CODE_OF_CONDUCT.md file exists."""
        coc_path = os.path.join(repo_root, "CODE_OF_CONDUCT.md")
        assert os.path.exists(coc_path), "CODE_OF_CONDUCT.md not found"

    def test_gitignore_exists(self, repo_root):
        """Test that .gitignore file exists."""
        gitignore_path = os.path.join(repo_root, ".gitignore")
        assert os.path.exists(gitignore_path), ".gitignore not found"

    def test_deploy_script_in_all_domains(self, deploy_script_paths):
        """Test that deploy.sh exists in all domains."""
        for domain, path in deploy_script_paths.items():
            assert os.path.exists(path), f"deploy.sh not found in {domain}"

    def test_params_json_in_all_domains(self, params_json_paths):
        """Test that params.json exists in all domains."""
        for domain, path in params_json_paths.items():
            assert os.path.exists(path), f"params.json not found in {domain}"

    def test_introduction_markdown_in_domains(self, domain_paths):
        """Test that introduction markdown files exist in domains."""
        expected_intros = {
            "Media": "Media_00_Introduction_to_Amazon_Personalize.md",
            "Retail": "Retail_00_Introduction_to_Amazon_Personalize.md",
            "NewsPublishing": "News_00_Introduction_to_Amazon_Personalize.md",
            "TravelGenAI": "Travel_00_Introduction_to_Amazon_Personalize.md",
        }

        for domain, intro_file in expected_intros.items():
            domain_path = domain_paths.get(domain)
            intro_path = os.path.join(domain_path, intro_file)
            assert os.path.exists(intro_path), f"{intro_file} not found in {domain}"


class TestDomainCompleteness:
    """Test suite for domain completeness validation."""

    def test_media_domain_has_required_files(self, domain_paths):
        """Test that Media domain has all required files."""
        media_path = domain_paths.get("Media")
        required_files = [
            "deploy.sh",
            "params.json",
            "README.md",
            "Media_00_Introduction_to_Amazon_Personalize.md",
            "Media_01_Data_Preparation.ipynb",
            "Media_02_Data_Import.ipynb",
            "Media_03_Training.ipynb",
            "Media_04_Inference.ipynb",
            "Media_05_Optional_Personalized_Emails_with_Amazon_Personalize_and_Generative_AI.ipynb",
            "Media_06_Clean_Up.ipynb",
        ]

        for filename in required_files:
            file_path = os.path.join(media_path, filename)
            assert os.path.exists(file_path), f"Media/{filename} not found"

    def test_retail_domain_has_required_files(self, domain_paths):
        """Test that Retail domain has all required files."""
        retail_path = domain_paths.get("Retail")
        required_files = [
            "deploy.sh",
            "params.json",
            "params_data.json",
            "products.yaml",
            "products.db",
            "README.md",
            "Retail_00_Introduction_to_Amazon_Personalize.md",
            "Retail_01_Data_Layer.ipynb",
            "Retail_02_Training_Layer.ipynb",
            "Retail_03_Inference_Layer.ipynb",
            "Retail_04_Optional_Recommender_Agent.ipynb",
            "Retail_05_Optional_Batch_Inference.ipynb",
            "Retail_06_Clean_Up.ipynb",
        ]

        for filename in required_files:
            file_path = os.path.join(retail_path, filename)
            assert os.path.exists(file_path), f"Retail/{filename} not found"

    def test_news_domain_has_required_files(self, domain_paths):
        """Test that NewsPublishing domain has all required files."""
        news_path = domain_paths.get("NewsPublishing")
        required_files = [
            "deploy.sh",
            "params.json",
            "params_data.json",
            "README.md",
            "News_00_Introduction_to_Amazon_Personalize.md",
            "News_01_Data_Layer.ipynb",
            "News_02_Training_Layer.ipynb",
            "News_03_Inference_Layer.ipynb",
            "News_04_Clean_Up.ipynb",
        ]

        for filename in required_files:
            file_path = os.path.join(news_path, filename)
            assert os.path.exists(file_path), f"NewsPublishing/{filename} not found"

    def test_travel_domain_has_required_files(self, domain_paths):
        """Test that TravelGenAI domain has all required files."""
        travel_path = domain_paths.get("TravelGenAI")
        required_files = [
            "deploy.sh",
            "params.json",
            "data_files.json",
            "ticketing_template.txt",
            "top50inHK.json",
            "README.md",
            "Travel_00_Introduction_to_Amazon_Personalize.md",
            "Travel_01_Personalize_User_Segmentation.ipynb",
            "Travel_02_Generative_AI_Marketing_Campaign.ipynb",
            "Travel_03_Content_Moderation_Generative_AI.ipynb",
            "Travel_04_Clean_Up.ipynb",
        ]

        for filename in required_files:
            file_path = os.path.join(travel_path, filename)
            assert os.path.exists(file_path), f"TravelGenAI/{filename} not found"


class TestFileNamingConventions:
    """Test suite for file naming convention validation."""

    def test_notebook_naming_convention(self, domain_paths):
        """Test that notebooks follow naming conventions."""
        naming_patterns = {
            "Media": "Media_",
            "Retail": "Retail_",
            "NewsPublishing": "News_",
            "TravelGenAI": "Travel_",
        }

        for domain, prefix in naming_patterns.items():
            domain_path = domain_paths.get(domain)
            if os.path.exists(domain_path):
                notebooks = [f for f in os.listdir(domain_path) if f.endswith(".ipynb")]
                for notebook in notebooks:
                    assert notebook.startswith(prefix), (
                        f"{domain}/{notebook} should start with '{prefix}'"
                    )

    def test_notebook_numbering_sequence(self, domain_paths):
        """Test that notebooks are numbered sequentially."""
        for domain, path in domain_paths.items():
            if os.path.exists(path):
                notebooks = sorted([f for f in os.listdir(path) if f.endswith(".ipynb")])
                if notebooks:
                    numbers = []
                    for notebook in notebooks:
                        parts = notebook.split("_")
                        if len(parts) >= 2 and parts[1].isdigit():
                            numbers.append(int(parts[1]))

                    if numbers:
                        expected_start = min(numbers)
                        for i, num in enumerate(sorted(numbers)):
                            expected = expected_start + i
                            assert num == expected or num == expected + 1, (
                                f"{domain} notebooks should be numbered sequentially"
                            )


class TestStaticAssets:
    """Test suite for static assets validation."""

    def test_static_directory_exists(self, repo_root):
        """Test that static directory exists if referenced."""
        static_path = os.path.join(repo_root, "static")
        if os.path.exists(static_path):
            assert os.path.isdir(static_path), "static should be a directory"

    def test_image_directories_are_directories(self, domain_paths):
        """Test that image directories are actually directories."""
        for domain, path in domain_paths.items():
            images_dir = os.path.join(path, "images")
            images_dir_cap = os.path.join(path, "Images")

            if os.path.exists(images_dir):
                assert os.path.isdir(images_dir), f"{domain}/images should be a directory"
            elif os.path.exists(images_dir_cap):
                assert os.path.isdir(images_dir_cap), f"{domain}/Images should be a directory"

    def test_travel_image_file_exists(self, domain_paths):
        """Test that TravelGenAI has the image_to_image1.png file."""
        travel_path = domain_paths.get("TravelGenAI")
        image_file = os.path.join(travel_path, "image_to_image1.png")
        assert os.path.exists(image_file), "TravelGenAI/image_to_image1.png not found"
