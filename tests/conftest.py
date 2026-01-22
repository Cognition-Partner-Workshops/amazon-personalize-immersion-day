"""
Pytest configuration and fixtures for amazon-personalize-immersion-day tests.
"""

import os
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOMAINS = ["Media", "Retail", "NewsPublishing", "TravelGenAI"]


@pytest.fixture
def repo_root():
    """Return the repository root directory."""
    return REPO_ROOT


@pytest.fixture
def domains():
    """Return list of domain directories."""
    return DOMAINS


@pytest.fixture
def cloudformation_template_path(repo_root):
    """Return path to the main CloudFormation template."""
    return os.path.join(repo_root, "PersonalizeIDPretrained.yaml")


@pytest.fixture
def domain_paths(repo_root, domains):
    """Return dictionary of domain names to their directory paths."""
    return {domain: os.path.join(repo_root, domain) for domain in domains}


@pytest.fixture
def deploy_script_paths(domain_paths):
    """Return dictionary of domain names to their deploy.sh paths."""
    return {domain: os.path.join(path, "deploy.sh") for domain, path in domain_paths.items()}


@pytest.fixture
def params_json_paths(domain_paths):
    """Return dictionary of domain names to their params.json paths."""
    return {domain: os.path.join(path, "params.json") for domain, path in domain_paths.items()}
