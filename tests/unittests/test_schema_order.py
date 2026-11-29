import json
import os
import subprocess
import sys
import unittest

# BiddingScheme's fields as discovery merges its subtypes, in a fresh process.
SCRIPT = """
import json
import tap_bing_ads
from bingads.service_client import ServiceClient
client = ServiceClient('CampaignManagementService', 'v13', authorization_data=None)
class Wrapper:
    soap_client = client.soap_client
scheme = tap_bing_ads.get_type_map(Wrapper)['Campaign']['properties']['BiddingScheme']
print(json.dumps([[k for k in s.get('properties', {})] for s in scheme['anyOf']]))
"""


class TestSubtypeOrder(unittest.TestCase):
    def test_subtypes_merge_in_the_same_order_whatever_the_hash_seed(self):
        """A set of subtype names iterated in an order set by the process's hash seed, so the
        merged STRUCT's field order changed from run to run."""
        orders = set()
        for seed in ('1', '2', '3', '4'):
            done = subprocess.run(
                [sys.executable, '-c', SCRIPT],
                env={**os.environ, 'PYTHONHASHSEED': seed},
                capture_output=True, text=True, timeout=300, check=False,
            )
            if done.returncode != 0:
                self.skipTest('the CampaignManagementService WSDL did not load: ' + done.stderr[-300:])
            orders.add(done.stdout.strip().splitlines()[-1])
        self.assertEqual(len(orders), 1, orders)
        self.assertGreater(len(json.loads(orders.pop())), 1)
