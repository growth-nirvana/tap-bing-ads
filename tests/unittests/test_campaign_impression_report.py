import unittest

import tap_bing_ads
from tap_bing_ads import reports


PROPS = ['AccountId', 'TimePeriod', 'CampaignId', 'DeviceOS', 'TopVsOther', 'DeliveredMatchType',
         'ImpressionSharePercent', 'ImpressionLostToBudgetPercent', '_sdc_report_datetime', 'run_id']


def field_meta(mdata, field):
    return next(m['metadata'] for m in mdata if m['breadcrumb'] == ['properties', field])


class TestCampaignImpressionReport(unittest.TestCase):
    def test_stream_maps_to_campaign_performance_report(self):
        self.assertEqual('CampaignPerformanceReport',
                         tap_bing_ads.get_report_name_for_stream('campaign_impression_performance_report'))
        self.assertIn('campaign_impression_performance_report', tap_bing_ads.get_report_stream_names())
        self.assertIn('campaign_performance_report', tap_bing_ads.get_report_stream_names())

    def test_required_fields_are_automatic(self):
        mdata = tap_bing_ads.get_report_metadata(
            'campaign_impression_performance_report', {'properties': {p: {} for p in PROPS}})
        for f in ['AccountId', 'TimePeriod', 'CampaignId', 'ImpressionSharePercent']:
            self.assertEqual('automatic', field_meta(mdata, f)['inclusion'], f)
        self.assertEqual('available', field_meta(mdata, 'DeliveredMatchType')['inclusion'])

    def test_takes_campaign_performance_report_exclusions(self):
        mdata = tap_bing_ads.get_report_metadata(
            'campaign_impression_performance_report', {'properties': {p: {} for p in PROPS}})
        excluded = field_meta(mdata, 'ImpressionSharePercent').get('fieldExclusions', [])
        self.assertIn(['properties', 'DeviceOS'], excluded)
        self.assertIn(['properties', 'TopVsOther'], excluded)
        self.assertNotIn(['properties', 'DeliveredMatchType'], excluded)

    def test_required_fields_listed(self):
        self.assertIn('campaign_impression_performance_report', reports.REPORT_SPECIFIC_REQUIRED_FIELDS)


if __name__ == '__main__':
    unittest.main()
