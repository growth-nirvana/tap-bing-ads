#!/usr/bin/env python

from setuptools import setup, find_packages

setup(
    name='tap-bing-ads',
    version="2.3.1",
    description='Singer.io tap for extracting data from the Bing Ads API',
    author='Stitch',
    url='http://singer.io',
    classifiers=['Programming Language :: Python :: 3 :: Only'],
    py_modules=['tap_bingads'],
    install_requires=[
        'arrow==0.12.0',
        # 13.0.31: its WSDL knows every campaign type (Hotel, PerformanceMax, App, ObjectiveBased);
        # 13.0.11.1's stopped at Audience. It no longer imports pkg_resources, so no setuptools pin.
        'bingads==13.0.31',
        'requests==2.31.0',
        'singer-python==6.0.0',
        'backoff==2.2.1',
    ],
    extras_require={
        'test': [
            'pylint==3.0.3'
        ],
        'dev': [
            'ipdb'
        ]
    },
    entry_points='''
      [console_scripts]
      tap-bing-ads=tap_bing_ads:main
    ''',
    packages=find_packages()
)
