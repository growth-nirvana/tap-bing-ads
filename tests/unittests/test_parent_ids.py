import unittest
from unittest import mock

import tap_bing_ads
from tap_bing_ads import PARENT_FIELDS, get_stream_def, sync_ad_groups, sync_campaigns, with_parent_field


def schema():
    return {'type': ['null', 'object'], 'properties': {'Id': {'type': ['null', 'integer']}, 'Name': {'type': ['null', 'string']}}}


class TestParentIds(unittest.TestCase):
    """Each core entity carries its parent id, which the Campaign Management API leaves off."""

    def test_schema_gets_the_parent_field_without_changing_the_shared_type(self):
        shared = schema()
        for stream, (field, _) in PARENT_FIELDS.items():
            self.assertEqual(with_parent_field(stream, shared)['properties'][field]['type'], ['null', 'integer'])
        self.assertEqual(set(shared['properties']), {'Id', 'Name'})
        self.assertNotIn('AccountId', with_parent_field('accounts', schema())['properties'])

    def test_discovery_marks_the_parent_field_automatic(self):
        stream = get_stream_def('campaigns', schema(), pks=['Id'])
        self.assertIn('AccountId', stream['schema']['properties'])
        automatic = [entry['breadcrumb'] for entry in stream['metadata'] if entry['metadata'].get('inclusion') == 'automatic']
        self.assertIn(('properties', 'AccountId'), [tuple(crumb) for crumb in automatic])

    @mock.patch('tap_bing_ads.singer.write_records')
    @mock.patch('tap_bing_ads.singer.write_schema')
    @mock.patch('tap_bing_ads.get_selected_fields', return_value=['Id', 'Name'])
    @mock.patch('tap_bing_ads.get_core_schema', side_effect=lambda client, obj: schema())
    @mock.patch('tap_bing_ads.sobject_to_dict')
    def test_campaigns_and_ad_groups_carry_their_parent(self, to_dict, _core, _selected, write_schema, write_records):
        tap_bing_ads.RUN_ID = 1
        client = mock.Mock()
        to_dict.return_value = {'Campaign': [{'Id': 11, 'Name': 'a'}]}

        ids = list(sync_campaigns(client, '141698712', {'campaigns': mock.Mock()}))

        client.GetCampaignsByAccountId.assert_called_once_with(AccountId='141698712', CampaignType='Search Shopping DynamicSearchAds Audience Hotel PerformanceMax App ObjectiveBased')
        self.assertEqual(ids, [11])
        self.assertEqual(write_records.call_args[0][1][0]['AccountId'], 141698712)
        self.assertIn('AccountId', write_schema.call_args[0][1]['properties'])

        to_dict.return_value = {'AdGroup': [{'Id': 21, 'Name': 'g'}]}
        sync_ad_groups(client, '141698712', [11], {'ad_groups': mock.Mock()})
        self.assertEqual(write_records.call_args[0][1][0]['CampaignId'], 11)
        self.assertIn('CampaignId', write_schema.call_args[0][1]['properties'])
