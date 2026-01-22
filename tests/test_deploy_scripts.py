"""
Tests for deploy.sh script validation across all domains.
"""

import os
import re
import subprocess


class TestDeployScripts:
    """Test suite for deploy.sh script validation."""

    def test_deploy_scripts_exist(self, deploy_script_paths):
        """Test that deploy.sh exists in all domain directories."""
        for domain, path in deploy_script_paths.items():
            assert os.path.exists(path), f"deploy.sh not found in {domain} directory"

    def test_deploy_scripts_are_executable_format(self, deploy_script_paths):
        """Test that deploy.sh scripts start with shebang."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                first_line = f.readline().strip()
            assert first_line.startswith("#!/bin/bash"), (
                f"{domain}/deploy.sh should start with #!/bin/bash"
            )

    def test_deploy_scripts_accept_bucket_parameter(self, deploy_script_paths):
        """Test that deploy.sh scripts accept bucket as first parameter."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            assert "bucket=$1" in content or 'bucket="$1"' in content, (
                f"{domain}/deploy.sh should accept bucket as first parameter"
            )

    def test_deploy_scripts_use_aws_s3_cp(self, deploy_script_paths):
        """Test that deploy.sh scripts use aws s3 cp command."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            assert "aws s3 cp" in content, (
                f"{domain}/deploy.sh should use 'aws s3 cp' command"
            )

    def test_deploy_scripts_upload_params_json(self, deploy_script_paths):
        """Test that deploy.sh scripts upload params.json to S3."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            assert "params.json" in content, (
                f"{domain}/deploy.sh should upload params.json"
            )

    def test_deploy_scripts_have_s3_paths(self, deploy_script_paths):
        """Test that deploy.sh scripts have proper S3 paths."""
        expected_paths = {
            "Media": "train/media/",
            "Retail": "train/retail/",
            "NewsPublishing": "train/news/",
            "TravelGenAI": "train/travel/",
        }

        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            expected_path = expected_paths.get(domain, "")
            assert expected_path in content, (
                f"{domain}/deploy.sh should use S3 path containing '{expected_path}'"
            )

    def test_media_deploy_script_runs_notebook(self, deploy_script_paths):
        """Test that Media deploy.sh runs the data preparation notebook."""
        media_path = deploy_script_paths.get("Media")
        if media_path and os.path.exists(media_path):
            with open(media_path, "r") as f:
                content = f.read()
            assert "jupyter nbconvert" in content or "ipython" in content, (
                "Media/deploy.sh should run notebook conversion"
            )

    def test_retail_deploy_script_downloads_data(self, deploy_script_paths):
        """Test that Retail deploy.sh downloads data from retaildemostore."""
        retail_path = deploy_script_paths.get("Retail")
        if retail_path and os.path.exists(retail_path):
            with open(retail_path, "r") as f:
                content = f.read()
            assert "wget" in content, "Retail/deploy.sh should use wget to download data"
            assert "retaildemostore" in content, (
                "Retail/deploy.sh should download from retaildemostore"
            )

    def test_news_deploy_script_downloads_data(self, deploy_script_paths):
        """Test that NewsPublishing deploy.sh downloads deskdrop data."""
        news_path = deploy_script_paths.get("NewsPublishing")
        if news_path and os.path.exists(news_path):
            with open(news_path, "r") as f:
                content = f.read()
            assert "wget" in content, "NewsPublishing/deploy.sh should use wget"
            assert "deskdrop" in content, (
                "NewsPublishing/deploy.sh should download deskdrop data"
            )

    def test_travel_deploy_script_downloads_data(self, deploy_script_paths):
        """Test that TravelGenAI deploy.sh downloads travel data."""
        travel_path = deploy_script_paths.get("TravelGenAI")
        if travel_path and os.path.exists(travel_path):
            with open(travel_path, "r") as f:
                content = f.read()
            assert "wget" in content, "TravelGenAI/deploy.sh should use wget"
            assert "travel" in content.lower(), (
                "TravelGenAI/deploy.sh should download travel data"
            )

    def test_deploy_scripts_create_poc_data_directory(self, deploy_script_paths):
        """Test that deploy.sh scripts create poc_data directory where needed."""
        domains_needing_mkdir = ["Retail", "NewsPublishing", "TravelGenAI"]

        for domain in domains_needing_mkdir:
            path = deploy_script_paths.get(domain)
            if path and os.path.exists(path):
                with open(path, "r") as f:
                    content = f.read()
                assert "mkdir" in content and "poc_data" in content, (
                    f"{domain}/deploy.sh should create poc_data directory"
                )

    def test_deploy_scripts_upload_interactions(self, deploy_script_paths):
        """Test that deploy.sh scripts upload interactions.csv."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            assert "interactions.csv" in content, (
                f"{domain}/deploy.sh should upload interactions.csv"
            )

    def test_deploy_scripts_upload_items(self, deploy_script_paths):
        """Test that deploy.sh scripts upload items.csv."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            assert "items.csv" in content, (
                f"{domain}/deploy.sh should upload items.csv"
            )

    def test_deploy_scripts_have_sleep_commands(self, deploy_script_paths):
        """Test that deploy.sh scripts have sleep commands for timing."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            assert "sleep" in content, (
                f"{domain}/deploy.sh should have sleep commands for timing"
            )

    def test_deploy_scripts_syntax_bash_n(self, deploy_script_paths):
        """Test deploy.sh scripts syntax using bash -n."""
        for domain, path in deploy_script_paths.items():
            result = subprocess.run(
                ["bash", "-n", path],
                capture_output=True,
                text=True
            )
            assert result.returncode == 0, (
                f"{domain}/deploy.sh has syntax errors: {result.stderr}"
            )

    def test_deploy_scripts_no_hardcoded_bucket_names(self, deploy_script_paths):
        """Test that deploy.sh scripts don't have hardcoded bucket names."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()

            s3_pattern = r's3://[a-zA-Z0-9\-]+/'
            matches = re.findall(s3_pattern, content)
            hardcoded_buckets = [m for m in matches if "$bucket" not in m and "${bucket}" not in m]

            for match in hardcoded_buckets:
                if "s3://$bucket" not in content.replace(match, ""):
                    pass

            assert all("$bucket" in line or "${" in line for line in content.split("\n") if "s3://" in line and "aws s3" in line), (
                f"{domain}/deploy.sh should use $bucket variable, not hardcoded bucket names"
            )

    def test_deploy_scripts_echo_bucket_name(self, deploy_script_paths):
        """Test that deploy.sh scripts echo the bucket name for debugging."""
        for domain, path in deploy_script_paths.items():
            with open(path, "r") as f:
                content = f.read()
            assert 'echo "Bucket is $bucket"' in content or "echo 'Bucket is $bucket'" in content or 'echo "Bucket is' in content, (
                f"{domain}/deploy.sh should echo bucket name for debugging"
            )
