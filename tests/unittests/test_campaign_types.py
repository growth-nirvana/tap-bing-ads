import unittest
from unittest import mock

import tap_bing_ads
from tap_bing_ads import CAMPAIGN_TYPES, has_ad_groups, sync_campaigns, sync_core_objects


class TestCampaignTypes(unittest.TestCase):
    def test_every_campaign_type_is_asked_for(self):
        client = mock.Mock()
        client.GetCampaignsByAccountId.return_value = None
        with mock.patch.object(tap_bing_ads, 'sobject_to_dict', return_value={}):
            self.assertEqual(sync_campaigns(client, '123', {}), [])
        client.GetCampaignsByAccountId.assert_called_once_with(
            AccountId='123',
            CampaignType='Search Shopping DynamicSearchAds Audience Hotel PerformanceMax App ObjectiveBased')
        self.assertEqual(len(CAMPAIGN_TYPES), 8)

    def test_performance_max_has_no_ad_groups(self):
        self.assertFalse(has_ad_groups({'CampaignType': 'PerformanceMax'}))
        self.assertFalse(has_ad_groups({'CampaignType': ['PerformanceMax']}))
        for campaign_type in ['Search', 'Shopping', 'Audience', 'Hotel', 'App', 'ObjectiveBased', 'DynamicSearchAds']:
            self.assertTrue(has_ad_groups({'CampaignType': campaign_type}), campaign_type)
        self.assertTrue(has_ad_groups({}))

    def test_ad_groups_asked_only_for_campaigns_that_have_them(self):
        campaigns = [
            {'Id': 1, 'CampaignType': 'Search'},
            {'Id': 2, 'CampaignType': 'PerformanceMax'},
            {'Id': 3, 'CampaignType': 'Shopping'},
        ]
        client = mock.Mock()
        with mock.patch.object(tap_bing_ads, 'create_sdk_client', return_value=client), \
             mock.patch.object(tap_bing_ads, 'sobject_to_dict', side_effect=[{'Campaign': campaigns}, {}, {}]), \
             mock.patch.object(tap_bing_ads, 'core_stream_schema', return_value={'properties': {}}), \
             mock.patch('singer.write_schema'), mock.patch('singer.write_records') as write_records:
            catalog_entry = mock.Mock(metadata=None)
            sync_core_objects('123', {'campaigns': catalog_entry, 'ad_groups': catalog_entry})

        # Every campaign is written, the Performance Max one too, with its account id
        written = write_records.call_args_list[0][0][1]
        self.assertEqual([c['Id'] for c in written], [1, 2, 3])
        self.assertTrue(all(c['AccountId'] == 123 for c in written))
        asked = [call.kwargs['CampaignId'] for call in client.GetAdGroupsByCampaignId.call_args_list]
        self.assertEqual(asked, [1, 3])
