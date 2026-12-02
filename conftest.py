import os


def pytest_configure(config):
    """Redirect CKAN_SQLALCHEMY_URL to the test database.

    In Docker the CKAN_SQLALCHEMY_URL env var points at the production DB and
    overrides whatever sqlalchemy.url is set in test-core.ini.  Swap it for
    TEST_CKAN_SQLALCHEMY_URL here, before pytest-ckan reads the config in
    pytest_sessionstart, so tests never touch the production database.
    """
    test_url = os.environ.get("TEST_CKAN_SQLALCHEMY_URL")
    if test_url:
        os.environ["CKAN_SQLALCHEMY_URL"] = test_url

    test_ds_url = os.environ.get("TEST_CKAN_DATASTORE_WRITE_URL")
    if test_ds_url:
        os.environ["CKAN_DATASTORE_WRITE_URL"] = test_ds_url
