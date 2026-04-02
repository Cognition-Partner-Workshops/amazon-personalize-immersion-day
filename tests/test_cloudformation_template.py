"""
Tests for the CloudFormation template PersonalizeIDPretrained.yaml.

Validates template structure, resource definitions, parameter constraints,
and IAM policy configurations using cfn-lint's YAML decoder.
"""
import unittest
import os

from cfnlint.decode import cfn_yaml


def load_template():
    """Load the CloudFormation template using cfn-lint's decoder."""
    template_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'PersonalizeIDPretrained.yaml'
    )
    with open(template_path, 'r') as f:
        raw_content = f.read()
    template = cfn_yaml.load(template_path)
    if isinstance(template, tuple):
        template = template[0]
    return raw_content, template


class TestTemplateStructure(unittest.TestCase):
    """Tests for overall template structure."""

    @classmethod
    def setUpClass(cls):
        cls.raw_content, cls.template = load_template()

    def test_template_has_aws_format_version(self):
        self.assertEqual(self.template.get('AWSTemplateFormatVersion'), '2010-09-09')

    def test_template_has_description(self):
        self.assertIn('Description', self.template)
        self.assertIn('Personalize', self.template['Description'])

    def test_template_has_parameters(self):
        self.assertIn('Parameters', self.template)

    def test_template_has_resources(self):
        self.assertIn('Resources', self.template)

    def test_template_has_outputs(self):
        self.assertIn('Outputs', self.template)


class TestParameters(unittest.TestCase):
    """Tests for CloudFormation parameters."""

    @classmethod
    def setUpClass(cls):
        _, cls.template = load_template()
        cls.params = cls.template['Parameters']

    def test_notebook_name_parameter_exists(self):
        self.assertIn('NotebookName', self.params)

    def test_notebook_name_default(self):
        self.assertEqual(
            self.params['NotebookName']['Default'],
            'AmazonPersonalizeImmersionDay'
        )

    def test_notebook_name_type(self):
        self.assertEqual(self.params['NotebookName']['Type'], 'String')

    def test_volume_size_parameter_exists(self):
        self.assertIn('VolumeSize', self.params)

    def test_volume_size_type(self):
        self.assertEqual(self.params['VolumeSize']['Type'], 'Number')

    def test_volume_size_default(self):
        self.assertEqual(self.params['VolumeSize']['Default'], 64)

    def test_volume_size_min_value(self):
        self.assertEqual(self.params['VolumeSize']['MinValue'], 5)

    def test_volume_size_max_value(self):
        self.assertEqual(self.params['VolumeSize']['MaxValue'], 16384)

    def test_domain_parameter_exists(self):
        self.assertIn('domain', self.params)

    def test_domain_type(self):
        self.assertEqual(self.params['domain']['Type'], 'String')

    def test_domain_default(self):
        self.assertEqual(self.params['domain']['Default'], 'TravelGenAI')

    def test_domain_allowed_values(self):
        allowed = self.params['domain']['AllowedValues']
        self.assertIn('Media', allowed)
        self.assertIn('Retail', allowed)
        self.assertIn('NewsPublishing', allowed)
        self.assertIn('TravelGenAI', allowed)
        self.assertEqual(len(allowed), 4)


class TestResources(unittest.TestCase):
    """Tests for CloudFormation resources."""

    @classmethod
    def setUpClass(cls):
        _, cls.template = load_template()
        cls.resources = cls.template['Resources']

    def test_mlops_stack_exists(self):
        self.assertIn('MLOpsStack', self.resources)

    def test_mlops_stack_type(self):
        self.assertEqual(
            self.resources['MLOpsStack']['Type'],
            'AWS::CloudFormation::Stack'
        )

    def test_bucket_janitor_exists(self):
        self.assertIn('BucketJanitor', self.resources)

    def test_bucket_janitor_type(self):
        self.assertEqual(
            self.resources['BucketJanitor']['Type'],
            'AWS::Lambda::Function'
        )

    def test_bucket_janitor_runtime(self):
        self.assertEqual(
            self.resources['BucketJanitor']['Properties']['Runtime'],
            'python3.12'
        )

    def test_bucket_janitor_memory(self):
        self.assertEqual(
            self.resources['BucketJanitor']['Properties']['MemorySize'],
            128
        )

    def test_bucket_janitor_timeout(self):
        self.assertEqual(
            self.resources['BucketJanitor']['Properties']['Timeout'],
            60
        )

    def test_bucket_janitor_role_exists(self):
        self.assertIn('BucketJanitorRole', self.resources)

    def test_bucket_janitor_role_type(self):
        self.assertEqual(
            self.resources['BucketJanitorRole']['Type'],
            'AWS::IAM::Role'
        )

    def test_personalize_iam_role_exists(self):
        self.assertIn('PersonalizeIamRole', self.resources)

    def test_personalize_iam_role_type(self):
        self.assertEqual(
            self.resources['PersonalizeIamRole']['Type'],
            'AWS::IAM::Role'
        )

    def test_sagemaker_iam_role_exists(self):
        self.assertIn('SageMakerIamRole', self.resources)

    def test_sagemaker_iam_role_type(self):
        self.assertEqual(
            self.resources['SageMakerIamRole']['Type'],
            'AWS::IAM::Role'
        )

    def test_notebook_instance_exists(self):
        self.assertIn('NotebookInstance', self.resources)

    def test_notebook_instance_type(self):
        self.assertEqual(
            self.resources['NotebookInstance']['Type'],
            'AWS::SageMaker::NotebookInstance'
        )

    def test_notebook_instance_size(self):
        self.assertEqual(
            self.resources['NotebookInstance']['Properties']['InstanceType'],
            'ml.t3.medium'
        )

    def test_s3_bucket_access_policy_exists(self):
        self.assertIn('AmazonS3BucketAccessPolicy', self.resources)

    def test_s3_bucket_access_policy_type(self):
        self.assertEqual(
            self.resources['AmazonS3BucketAccessPolicy']['Type'],
            'AWS::IAM::ManagedPolicy'
        )

    def test_personalize_bucket_policy_exists(self):
        self.assertIn('PersonalizeBucketPolicy', self.resources)

    def test_personalize_bucket_policy_type(self):
        self.assertEqual(
            self.resources['PersonalizeBucketPolicy']['Type'],
            'AWS::S3::BucketPolicy'
        )

    def test_empty_s3_bucket_on_delete_exists(self):
        self.assertIn('EmptyS3BucketOnDelete', self.resources)

    def test_ssm_parameter_s3_bucket_exists(self):
        self.assertIn('PersonalizeS3Bucket', self.resources)

    def test_ssm_parameter_s3_bucket_type(self):
        self.assertEqual(
            self.resources['PersonalizeS3Bucket']['Type'],
            'AWS::SSM::Parameter'
        )

    def test_ssm_parameter_iam_role_exists(self):
        self.assertIn('PersonalizeIAMRole', self.resources)

    def test_ssm_parameter_iam_role_type(self):
        self.assertEqual(
            self.resources['PersonalizeIAMRole']['Type'],
            'AWS::SSM::Parameter'
        )

    def test_lifecycle_config_exists(self):
        self.assertIn('AmazonPersonalizeMLOpsLifecycleConfig', self.resources)

    def test_lifecycle_config_type(self):
        self.assertEqual(
            self.resources['AmazonPersonalizeMLOpsLifecycleConfig']['Type'],
            'AWS::SageMaker::NotebookInstanceLifecycleConfig'
        )

    def test_total_resource_count(self):
        """Verify expected number of resources."""
        self.assertEqual(len(self.resources), 12)


class TestIAMPolicies(unittest.TestCase):
    """Tests for IAM role configurations."""

    @classmethod
    def setUpClass(cls):
        _, cls.template = load_template()
        cls.resources = cls.template['Resources']

    def test_bucket_janitor_role_has_lambda_execution_policy(self):
        role = self.resources['BucketJanitorRole']
        managed_policies = role['Properties']['ManagedPolicyArns']
        self.assertIn(
            'arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole',
            managed_policies
        )

    def test_personalize_role_has_personalize_full_access(self):
        role = self.resources['PersonalizeIamRole']
        managed_policies = role['Properties']['ManagedPolicyArns']
        self.assertIn(
            'arn:aws:iam::aws:policy/service-role/AmazonPersonalizeFullAccess',
            managed_policies
        )

    def test_personalize_role_has_ssm_read_only(self):
        role = self.resources['PersonalizeIamRole']
        managed_policies = role['Properties']['ManagedPolicyArns']
        self.assertIn(
            'arn:aws:iam::aws:policy/AmazonSSMReadOnlyAccess',
            managed_policies
        )

    def test_sagemaker_role_has_sagemaker_full_access(self):
        role = self.resources['SageMakerIamRole']
        managed_policies = role['Properties']['ManagedPolicyArns']
        self.assertIn(
            'arn:aws:iam::aws:policy/AmazonSageMakerFullAccess',
            managed_policies
        )

    def test_sagemaker_role_has_personalize_access(self):
        role = self.resources['SageMakerIamRole']
        managed_policies = role['Properties']['ManagedPolicyArns']
        self.assertIn(
            'arn:aws:iam::aws:policy/service-role/AmazonPersonalizeFullAccess',
            managed_policies
        )

    def test_sagemaker_role_has_bedrock_policy(self):
        role = self.resources['SageMakerIamRole']
        policies = role['Properties']['Policies']
        policy_names = [p['PolicyName'] for p in policies]
        # Check there's a bedrock policy (name contains 'bedrock')
        has_bedrock = any('bedrock' in str(name).lower() for name in policy_names)
        self.assertTrue(has_bedrock)

    def test_sagemaker_role_has_comprehend_policy(self):
        role = self.resources['SageMakerIamRole']
        policies = role['Properties']['Policies']
        policy_names = [p['PolicyName'] for p in policies]
        has_comprehend = any('comprehend' in str(name).lower() for name in policy_names)
        self.assertTrue(has_comprehend)


class TestOutputs(unittest.TestCase):
    """Tests for CloudFormation outputs."""

    @classmethod
    def setUpClass(cls):
        _, cls.template = load_template()
        cls.outputs = cls.template['Outputs']

    def test_mlops_bucket_output_exists(self):
        self.assertIn('MLOpsBucket', self.outputs)

    def test_mlops_bucket_has_description(self):
        self.assertIn('Description', self.outputs['MLOpsBucket'])


class TestDeployScripts(unittest.TestCase):
    """Tests for deploy.sh scripts across all domains."""

    def _read_script(self, domain):
        script_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            domain, 'deploy.sh'
        )
        with open(script_path, 'r') as f:
            return f.read()

    def test_media_deploy_script_exists(self):
        content = self._read_script('Media')
        self.assertIn('#!/bin/bash', content)

    def test_media_deploy_uses_bucket_param(self):
        content = self._read_script('Media')
        self.assertIn('bucket=$1', content)

    def test_media_deploy_uploads_to_s3(self):
        content = self._read_script('Media')
        self.assertIn('aws s3 cp', content)
        self.assertIn('interactions.csv', content)
        self.assertIn('items.csv', content)
        self.assertIn('users.csv', content)

    def test_retail_deploy_script_exists(self):
        content = self._read_script('Retail')
        self.assertIn('#!/bin/bash', content)

    def test_retail_deploy_creates_poc_data(self):
        content = self._read_script('Retail')
        self.assertIn('mkdir poc_data', content)

    def test_retail_deploy_uses_wget(self):
        content = self._read_script('Retail')
        self.assertIn('wget', content)

    def test_retail_deploy_uploads_to_s3(self):
        content = self._read_script('Retail')
        self.assertIn('aws s3 cp', content)

    def test_travel_deploy_script_exists(self):
        content = self._read_script('TravelGenAI')
        self.assertIn('#!/bin/bash', content)

    def test_travel_deploy_uploads_travel_data(self):
        content = self._read_script('TravelGenAI')
        self.assertIn('travel_interactions.csv', content)
        self.assertIn('travel_items.csv', content)
        self.assertIn('travel_users.csv', content)

    def test_news_deploy_script_exists(self):
        content = self._read_script('NewsPublishing')
        self.assertIn('#!/bin/bash', content)

    def test_news_deploy_uploads_news_data(self):
        content = self._read_script('NewsPublishing')
        self.assertIn('deskdrop_interactions_automated.csv', content)
        self.assertIn('deskdrop_articles_automated.csv', content)

    def test_all_deploy_scripts_use_bucket_param(self):
        for domain in ['Media', 'Retail', 'TravelGenAI', 'NewsPublishing']:
            content = self._read_script(domain)
            self.assertIn('bucket=$1', content,
                          f'{domain}/deploy.sh missing bucket=$1')

    def test_all_deploy_scripts_upload_params_json(self):
        for domain in ['Media', 'Retail', 'TravelGenAI', 'NewsPublishing']:
            content = self._read_script(domain)
            self.assertIn('params.json', content,
                          f'{domain}/deploy.sh missing params.json upload')

    def test_media_deploy_uses_nbconvert(self):
        content = self._read_script('Media')
        self.assertIn('jupyter nbconvert', content)

    def test_media_deploy_uploads_to_media_prefix(self):
        content = self._read_script('Media')
        self.assertIn('train/media/', content)

    def test_retail_deploy_uploads_to_retail_prefix(self):
        content = self._read_script('Retail')
        self.assertIn('train/retail/', content)

    def test_travel_deploy_uploads_to_travel_prefix(self):
        content = self._read_script('TravelGenAI')
        self.assertIn('train/travel/', content)

    def test_news_deploy_uploads_to_news_prefix(self):
        content = self._read_script('NewsPublishing')
        self.assertIn('train/news/', content)


class TestLambdaFunctionCode(unittest.TestCase):
    """Tests for the Lambda function code embedded in the template."""

    @classmethod
    def setUpClass(cls):
        cls.raw_content, _ = load_template()

    def test_lambda_imports_boto3(self):
        self.assertIn('import boto3', self.raw_content)

    def test_lambda_imports_cfnresponse(self):
        self.assertIn('import cfnresponse', self.raw_content)

    def test_lambda_has_handler(self):
        self.assertIn('def lambda_handler(event, context)', self.raw_content)

    def test_lambda_handles_delete_event(self):
        self.assertIn("event['RequestType'] == 'Delete'", self.raw_content)

    def test_lambda_checks_versioning(self):
        self.assertIn('bucket_versioning_status.status', self.raw_content)

    def test_lambda_handles_versioned_objects(self):
        self.assertIn('object_versions', self.raw_content)

    def test_lambda_has_send_response_function(self):
        self.assertIn('def sendResponseCfn', self.raw_content)

    def test_lambda_sends_success_on_completion(self):
        self.assertIn('cfnresponse.SUCCESS', self.raw_content)

    def test_lambda_sends_failed_on_error(self):
        self.assertIn('cfnresponse.FAILED', self.raw_content)

    def test_lambda_handler_is_index(self):
        self.assertIn('index.lambda_handler', self.raw_content)


if __name__ == '__main__':
    unittest.main()
