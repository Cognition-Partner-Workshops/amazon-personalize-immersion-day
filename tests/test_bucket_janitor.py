"""
Tests for the BucketJanitor Lambda function logic extracted from PersonalizeIDPretrained.yaml.

The Lambda function empties S3 buckets upon CloudFormation stack deletion.
We test the pure logic by re-implementing and mocking AWS dependencies.
"""
import unittest
from unittest.mock import MagicMock, patch, call


# Re-implement the Lambda handler logic for testing
def lambda_handler(event, context, s3_resource, cfn_send):
    """
    Re-implementation of the BucketJanitor Lambda handler.
    Extracted from PersonalizeIDPretrained.yaml lines 100-158.
    """
    try:
        bucket_name = event['ResourceProperties']['BucketName']
        if event['RequestType'] == 'Delete':
            bucket_str = str(bucket_name)
            bucket_versioning_status = s3_resource.BucketVersioning(bucket_str)
            bucket = s3_resource.Bucket(bucket_str)
            if bucket_versioning_status.status == 'Enabled':
                object_keys = []
                for version in bucket.object_versions.all():
                    if version.object_key not in object_keys:
                        object_keys.append(version.object_key)
                for key in object_keys:
                    bucket.object_versions.filter(Prefix=key).delete()
            else:
                bucket.objects.all().delete()
        send_response_cfn(event, context, "SUCCESS", cfn_send)
    except Exception:
        send_response_cfn(event, context, "FAILED", cfn_send)


def send_response_cfn(event, context, response_status, cfn_send):
    """
    Re-implementation of sendResponseCfn from the Lambda function.
    """
    response_data = {}
    response_data['Data'] = {}
    cfn_send(event, context, response_status, response_data, "CustomResourcePhysicalID")


class TestBucketJanitorHandler(unittest.TestCase):
    """Tests for the BucketJanitor Lambda handler logic."""

    def setUp(self):
        self.s3_resource = MagicMock()
        self.cfn_send = MagicMock()
        self.context = MagicMock()

    def _make_event(self, request_type, bucket_name='test-bucket'):
        return {
            'RequestType': request_type,
            'ResourceProperties': {
                'BucketName': bucket_name
            }
        }

    def test_delete_event_with_versioning_enabled(self):
        """On Delete with versioning enabled, should delete all object versions."""
        event = self._make_event('Delete')
        versioning = MagicMock()
        versioning.status = 'Enabled'
        self.s3_resource.BucketVersioning.return_value = versioning

        bucket = MagicMock()
        version1 = MagicMock()
        version1.object_key = 'file1.txt'
        version2 = MagicMock()
        version2.object_key = 'file1.txt'  # duplicate key, different version
        version3 = MagicMock()
        version3.object_key = 'file2.txt'
        bucket.object_versions.all.return_value = [version1, version2, version3]
        self.s3_resource.Bucket.return_value = bucket

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        # Should filter by unique keys only
        self.assertEqual(bucket.object_versions.filter.call_count, 2)
        bucket.object_versions.filter.assert_any_call(Prefix='file1.txt')
        bucket.object_versions.filter.assert_any_call(Prefix='file2.txt')
        self.cfn_send.assert_called_once_with(
            event, self.context, "SUCCESS", {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_delete_event_without_versioning(self):
        """On Delete without versioning, should delete all objects."""
        event = self._make_event('Delete')
        versioning = MagicMock()
        versioning.status = None
        self.s3_resource.BucketVersioning.return_value = versioning

        bucket = MagicMock()
        self.s3_resource.Bucket.return_value = bucket

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        bucket.objects.all.return_value.delete.assert_not_called
        bucket.objects.all().delete.assert_called_once()
        self.cfn_send.assert_called_once_with(
            event, self.context, "SUCCESS", {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_create_event_does_not_delete(self):
        """On Create event, should not delete anything."""
        event = self._make_event('Create')

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        self.s3_resource.Bucket.assert_not_called()
        self.cfn_send.assert_called_once_with(
            event, self.context, "SUCCESS", {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_update_event_does_not_delete(self):
        """On Update event, should not delete anything."""
        event = self._make_event('Update')

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        self.s3_resource.Bucket.assert_not_called()
        self.cfn_send.assert_called_once_with(
            event, self.context, "SUCCESS", {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_exception_sends_failed_response(self):
        """On exception, should send FAILED response."""
        event = self._make_event('Delete')
        self.s3_resource.BucketVersioning.side_effect = Exception("Access denied")

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        self.cfn_send.assert_called_once_with(
            event, self.context, "FAILED", {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_missing_bucket_name_sends_failed(self):
        """Missing BucketName should trigger FAILED response."""
        event = {
            'RequestType': 'Delete',
            'ResourceProperties': {}
        }

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        self.cfn_send.assert_called_once_with(
            event, self.context, "FAILED", {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_empty_bucket_versioning_enabled(self):
        """Versioning enabled but no objects should succeed without errors."""
        event = self._make_event('Delete')
        versioning = MagicMock()
        versioning.status = 'Enabled'
        self.s3_resource.BucketVersioning.return_value = versioning

        bucket = MagicMock()
        bucket.object_versions.all.return_value = []
        self.s3_resource.Bucket.return_value = bucket

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        bucket.object_versions.filter.assert_not_called()
        self.cfn_send.assert_called_once_with(
            event, self.context, "SUCCESS", {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_bucket_name_converted_to_string(self):
        """BucketName should be converted to string before use."""
        event = self._make_event('Delete', bucket_name=12345)
        versioning = MagicMock()
        versioning.status = None
        self.s3_resource.BucketVersioning.return_value = versioning

        bucket = MagicMock()
        self.s3_resource.Bucket.return_value = bucket

        lambda_handler(event, self.context, self.s3_resource, self.cfn_send)

        self.s3_resource.BucketVersioning.assert_called_with('12345')
        self.s3_resource.Bucket.assert_called_with('12345')


class TestSendResponseCfn(unittest.TestCase):
    """Tests for the sendResponseCfn helper function."""

    def test_sends_success_response(self):
        cfn_send = MagicMock()
        event = {'RequestType': 'Create'}
        context = MagicMock()

        send_response_cfn(event, context, "SUCCESS", cfn_send)

        cfn_send.assert_called_once_with(
            event, context, "SUCCESS",
            {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_sends_failed_response(self):
        cfn_send = MagicMock()
        event = {'RequestType': 'Delete'}
        context = MagicMock()

        send_response_cfn(event, context, "FAILED", cfn_send)

        cfn_send.assert_called_once_with(
            event, context, "FAILED",
            {'Data': {}}, "CustomResourcePhysicalID"
        )

    def test_response_data_structure(self):
        """Verify response data has correct structure."""
        cfn_send = MagicMock()

        send_response_cfn({}, MagicMock(), "SUCCESS", cfn_send)

        response_data = cfn_send.call_args[0][3]
        self.assertIn('Data', response_data)
        self.assertEqual(response_data['Data'], {})


if __name__ == '__main__':
    unittest.main()
