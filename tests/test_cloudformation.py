"""
Tests for CloudFormation template validation.
"""

import os
import pytest
import yaml


class CloudFormationLoader(yaml.SafeLoader):
    """Custom YAML loader that handles CloudFormation intrinsic functions."""

    pass


def _construct_cfn_tag(loader, tag_suffix, node):
    """Construct CloudFormation intrinsic function tags."""
    if isinstance(node, yaml.ScalarNode):
        return {tag_suffix: loader.construct_scalar(node)}
    elif isinstance(node, yaml.SequenceNode):
        return {tag_suffix: loader.construct_sequence(node)}
    elif isinstance(node, yaml.MappingNode):
        return {tag_suffix: loader.construct_mapping(node)}
    return {tag_suffix: None}


CFN_TAGS = [
    "!Ref",
    "!GetAtt",
    "!Sub",
    "!Join",
    "!Select",
    "!Split",
    "!If",
    "!Not",
    "!Equals",
    "!And",
    "!Or",
    "!Condition",
    "!Base64",
    "!Cidr",
    "!FindInMap",
    "!GetAZs",
    "!ImportValue",
    "!Transform",
]

for tag in CFN_TAGS:
    tag_name = tag[1:]
    CloudFormationLoader.add_constructor(
        tag, lambda loader, node, t=tag_name: _construct_cfn_tag(loader, t, node)
    )

CloudFormationLoader.add_constructor(
    "!GetAtt",
    lambda loader, node: {"Fn::GetAtt": loader.construct_scalar(node).split(".")},
)


def load_cfn_yaml(file_path):
    """Load a CloudFormation YAML template."""
    with open(file_path, "r") as f:
        return yaml.load(f, Loader=CloudFormationLoader)


class TestCloudFormationTemplate:
    """Test suite for CloudFormation template validation."""

    def test_template_exists(self, cloudformation_template_path):
        """Test that the CloudFormation template file exists."""
        assert os.path.exists(cloudformation_template_path), (
            f"CloudFormation template not found at {cloudformation_template_path}"
        )

    def test_template_is_valid_yaml(self, cloudformation_template_path):
        """Test that the CloudFormation template is valid YAML."""
        try:
            template = load_cfn_yaml(cloudformation_template_path)
            assert template is not None, "Template is empty"
        except yaml.YAMLError as e:
            pytest.fail(f"Invalid YAML in CloudFormation template: {e}")

    def test_template_has_required_sections(self, cloudformation_template_path):
        """Test that the template has required CloudFormation sections."""
        template = load_cfn_yaml(cloudformation_template_path)

        required_sections = ["AWSTemplateFormatVersion", "Description", "Parameters", "Resources"]
        for section in required_sections:
            assert section in template, f"Missing required section: {section}"

    def test_template_has_required_parameters(self, cloudformation_template_path):
        """Test that the template has required parameters."""
        template = load_cfn_yaml(cloudformation_template_path)

        required_params = ["NotebookName", "VolumeSize", "domain"]
        parameters = template.get("Parameters", {})

        for param in required_params:
            assert param in parameters, f"Missing required parameter: {param}"

    def test_domain_parameter_allowed_values(self, cloudformation_template_path):
        """Test that domain parameter has correct allowed values."""
        template = load_cfn_yaml(cloudformation_template_path)

        domain_param = template.get("Parameters", {}).get("domain", {})
        allowed_values = domain_param.get("AllowedValues", [])

        expected_domains = ["Media", "Retail", "NewsPublishing", "TravelGenAI"]
        for domain in expected_domains:
            assert domain in allowed_values, f"Domain '{domain}' not in allowed values"

    def test_volume_size_constraints(self, cloudformation_template_path):
        """Test that VolumeSize parameter has proper constraints."""
        template = load_cfn_yaml(cloudformation_template_path)

        volume_param = template.get("Parameters", {}).get("VolumeSize", {})

        assert volume_param.get("Type") == "Number", "VolumeSize should be of type Number"
        assert volume_param.get("MinValue") == 5, "VolumeSize MinValue should be 5"
        assert volume_param.get("MaxValue") == 16384, "VolumeSize MaxValue should be 16384"

    def test_template_has_required_resources(self, cloudformation_template_path):
        """Test that the template has required resources."""
        template = load_cfn_yaml(cloudformation_template_path)

        required_resources = [
            "MLOpsStack",
            "BucketJanitor",
            "BucketJanitorRole",
            "PersonalizeIamRole",
            "SageMakerIamRole",
            "NotebookInstance",
            "AmazonPersonalizeMLOpsLifecycleConfig",
        ]
        resources = template.get("Resources", {})

        for resource in required_resources:
            assert resource in resources, f"Missing required resource: {resource}"

    def test_notebook_instance_configuration(self, cloudformation_template_path):
        """Test that NotebookInstance has correct configuration."""
        template = load_cfn_yaml(cloudformation_template_path)

        notebook = template.get("Resources", {}).get("NotebookInstance", {})
        properties = notebook.get("Properties", {})

        assert notebook.get("Type") == "AWS::SageMaker::NotebookInstance", (
            "NotebookInstance should be of type AWS::SageMaker::NotebookInstance"
        )
        assert properties.get("InstanceType") == "ml.t3.medium", (
            "NotebookInstance should use ml.t3.medium instance type"
        )

    def test_lambda_function_runtime(self, cloudformation_template_path):
        """Test that BucketJanitor Lambda uses supported runtime."""
        template = load_cfn_yaml(cloudformation_template_path)

        lambda_func = template.get("Resources", {}).get("BucketJanitor", {})
        properties = lambda_func.get("Properties", {})

        assert lambda_func.get("Type") == "AWS::Lambda::Function", (
            "BucketJanitor should be of type AWS::Lambda::Function"
        )
        runtime = properties.get("Runtime", "")
        assert runtime.startswith("python"), f"Lambda runtime should be Python, got {runtime}"

    def test_iam_roles_have_assume_role_policy(self, cloudformation_template_path):
        """Test that IAM roles have AssumeRolePolicyDocument."""
        template = load_cfn_yaml(cloudformation_template_path)

        iam_roles = ["BucketJanitorRole", "PersonalizeIamRole", "SageMakerIamRole"]
        resources = template.get("Resources", {})

        for role_name in iam_roles:
            role = resources.get(role_name, {})
            properties = role.get("Properties", {})
            assert "AssumeRolePolicyDocument" in properties, (
                f"{role_name} missing AssumeRolePolicyDocument"
            )

    def test_template_has_outputs(self, cloudformation_template_path):
        """Test that the template has outputs section."""
        template = load_cfn_yaml(cloudformation_template_path)

        assert "Outputs" in template, "Template should have Outputs section"
        outputs = template.get("Outputs", {})
        assert "MLOpsBucket" in outputs, "Template should output MLOpsBucket"

    def test_ssm_parameters_defined(self, cloudformation_template_path):
        """Test that SSM parameters are defined for bucket and IAM role."""
        template = load_cfn_yaml(cloudformation_template_path)

        resources = template.get("Resources", {})

        assert "PersonalizeS3Bucket" in resources, "Missing PersonalizeS3Bucket SSM parameter"
        assert "PersonalizeIAMRole" in resources, "Missing PersonalizeIAMRole SSM parameter"

        s3_param = resources.get("PersonalizeS3Bucket", {})
        assert s3_param.get("Type") == "AWS::SSM::Parameter", (
            "PersonalizeS3Bucket should be SSM Parameter"
        )

        iam_param = resources.get("PersonalizeIAMRole", {})
        assert iam_param.get("Type") == "AWS::SSM::Parameter", (
            "PersonalizeIAMRole should be SSM Parameter"
        )

    def test_cfn_lint_validation(self, cloudformation_template_path):
        """Test CloudFormation template with cfn-lint."""
        import subprocess

        try:
            result = subprocess.run(
                ["cfn-lint", cloudformation_template_path, "--format", "json"],
                capture_output=True,
                text=True,
            )

            if result.returncode != 0 and result.stdout:
                import json

                try:
                    errors = json.loads(result.stdout)
                    error_list = [e for e in errors if e.get("Level") == "Error"]
                    if error_list:
                        error_messages = "\n".join(
                            [f"  - {e.get('Message', 'Unknown error')}" for e in error_list]
                        )
                        pytest.fail(f"cfn-lint found errors:\n{error_messages}")
                except json.JSONDecodeError:
                    pass
        except FileNotFoundError:
            pytest.skip("cfn-lint not installed")

    def test_lifecycle_config_clones_correct_repo(self, cloudformation_template_path):
        """Test that lifecycle config clones the correct GitHub repository."""
        template = load_cfn_yaml(cloudformation_template_path)

        lifecycle_config = template.get("Resources", {}).get(
            "AmazonPersonalizeMLOpsLifecycleConfig", {}
        )
        properties = lifecycle_config.get("Properties", {})
        on_start = properties.get("OnStart", [])

        assert len(on_start) > 0, "Lifecycle config should have OnStart script"

        content = on_start[0].get("Content", {})
        if isinstance(content, dict) and "Base64" in content:
            script_content = content["Base64"]
            if isinstance(script_content, dict) and "Sub" in script_content:
                script = script_content["Sub"]
                assert "amazon-personalize-immersion-day" in script, (
                    "Lifecycle script should clone amazon-personalize-immersion-day repo"
                )
                assert "deploy.sh" in script, "Lifecycle script should run deploy.sh"
