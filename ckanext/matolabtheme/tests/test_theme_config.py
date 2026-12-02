"""Tests for the admin theme config view (banner/icon uploads and defaults)."""

import pytest

import ckan.tests.factories as factories
from ckan.plugins import toolkit as tk


@pytest.mark.ckan_config("ckan.plugins", "matolabtheme")
@pytest.mark.usefixtures("with_plugins", "clean_db")
class TestThemeConfigGet:
    def test_sysadmin_can_access(self, app):
        user = factories.SysadminWithToken(name="test_sysadmin")
        url = tk.url_for("matolabtheme.theme_config")
        response = app.get(url, headers={"Authorization": user["token"]})
        assert response.status_code == 200

    def test_anonymous_gets_403(self, app):
        url = tk.url_for("matolabtheme.theme_config")
        response = app.get(url, status=403)
        assert response.status_code == 403

    def test_regular_user_gets_403(self, app):
        user = factories.UserWithToken(name="test_regular_user")
        url = tk.url_for("matolabtheme.theme_config")
        response = app.get(url, headers={"Authorization": user["token"]}, status=403)
        assert response.status_code == 403

    def test_page_contains_upload_fields(self, app):
        user = factories.SysadminWithToken(name="test_sysadmin")
        url = tk.url_for("matolabtheme.theme_config")
        response = app.get(url, headers={"Authorization": user["token"]})
        body = response.body if isinstance(response.body, str) else response.body.decode()
        assert "banner_top" in body
        assert "banner_bottom" in body
        assert "favicon" in body
        assert "attribution_logo" in body

    def test_static_paths_render_as_url_not_upload(self, app):
        """Static default paths (/static/...) must render as is_upload=false.
        When is_upload=true the JS strips the path to just the filename, so a
        plain submit without selecting a file would corrupt the saved value."""
        user = factories.SysadminWithToken(name="test_sysadmin")
        url = tk.url_for("matolabtheme.theme_config")
        response = app.get(url, headers={"Authorization": user["token"]})
        body = response.body if isinstance(response.body, str) else response.body.decode()
        # When is_upload_enabled=True: static defaults render as URL mode (is_upload=false)
        # When is_upload_enabled=False: no image-upload module at all (also correct)
        assert 'data-module-is_upload="true"' not in body


@pytest.mark.ckan_config("ckan.plugins", "matolabtheme")
@pytest.mark.usefixtures("with_plugins", "clean_db")
class TestThemeConfigPost:
    def _post(self, app, token, data_dict):
        url = tk.url_for("matolabtheme.theme_config")
        return app.post(url, data=data_dict, headers={"Authorization": token})

    def _base_data(self):
        return {
            "ckanext.matolabtheme.banner_top": "/static/banner_top.svg",
            "ckanext.matolabtheme.banner_top_upload": "",
            "ckanext.matolabtheme.banner_bottom": "/static/banner_bottom.svg",
            "ckanext.matolabtheme.banner_bottom_upload": "",
            "ckanext.matolabtheme.favicon": "/static/Logo.svg",
            "ckanext.matolabtheme.favicon_upload": "",
            "ckanext.matolabtheme.attribution_logo": "/static/Logo.svg",
            "ckanext.matolabtheme.attribution_logo_upload": "",
            "save": "Update Config",
        }

    def test_post_redirects_on_success(self, app):
        user = factories.SysadminWithToken(name="test_sysadmin")
        response = self._post(app, user["token"], self._base_data())
        # webtest follows redirects automatically; 200 means redirect occurred successfully
        assert response.status_code == 200

    def test_save_static_default_preserves_path(self, app):
        """Submitting /static/banner_top.svg must save it unchanged.
        Before the fix, is_upload=True caused the JS to strip it to 'banner_top.svg',
        which the view then converted to /uploads/admin/banner_top.svg (broken URL)."""
        user = factories.SysadminWithToken(name="test_sysadmin")
        self._post(app, user["token"], self._base_data())
        assert tk.config.get("ckanext.matolabtheme.banner_top") == "/static/banner_top.svg"
        assert tk.config.get("ckanext.matolabtheme.banner_bottom") == "/static/banner_bottom.svg"
        assert tk.config.get("ckanext.matolabtheme.favicon") == "/static/Logo.svg"
        assert tk.config.get("ckanext.matolabtheme.attribution_logo") == "/static/Logo.svg"

    def test_external_url_not_converted_to_upload_path(self, app):
        """An https:// URL must never be treated as an upload filename.
        The view's url-to-upload-path transform only applies to bare filenames
        (no leading / or http), so external URLs must pass through unchanged."""
        user = factories.SysadminWithToken(name="test_sysadmin")
        data = self._base_data()
        data["ckanext.matolabtheme.banner_top"] = "https://example.com/banner.png"
        self._post(app, user["token"], data)
        saved = tk.config.get("ckanext.matolabtheme.banner_top")
        assert saved == "https://example.com/banner.png", (
            f"External URL was incorrectly transformed: {saved!r}"
        )

    def test_clear_banner_top_restores_default(self, app):
        """Clearing banner_top (Remove button: URL='', clear=true) must restore
        the declared default /static/banner_top.svg."""
        user = factories.SysadminWithToken(name="test_sysadmin")
        # Set a custom URL
        data = self._base_data()
        data["ckanext.matolabtheme.banner_top"] = "https://example.com/banner.png"
        self._post(app, user["token"], data)
        assert tk.config.get("ckanext.matolabtheme.banner_top") == "https://example.com/banner.png"

        # Clear it
        data = self._base_data()
        data["ckanext.matolabtheme.banner_top"] = ""
        data["ckanext.matolabtheme.clear_banner_top_upload"] = "true"
        self._post(app, user["token"], data)
        assert tk.config.get("ckanext.matolabtheme.banner_top") == "/static/banner_top.svg"

    def test_clear_all_fields_restores_all_defaults(self, app):
        """Clearing all four fields must restore each to its declared default."""
        user = factories.SysadminWithToken(name="test_sysadmin")
        data = {
            "ckanext.matolabtheme.banner_top": "",
            "ckanext.matolabtheme.banner_top_upload": "",
            "ckanext.matolabtheme.clear_banner_top_upload": "true",
            "ckanext.matolabtheme.banner_bottom": "",
            "ckanext.matolabtheme.banner_bottom_upload": "",
            "ckanext.matolabtheme.clear_banner_bottom_upload": "true",
            "ckanext.matolabtheme.favicon": "",
            "ckanext.matolabtheme.favicon_upload": "",
            "ckanext.matolabtheme.clear_favicon_upload": "true",
            "ckanext.matolabtheme.attribution_logo": "",
            "ckanext.matolabtheme.attribution_logo_upload": "",
            "ckanext.matolabtheme.clear_attribution_logo_upload": "true",
            "save": "Update Config",
        }
        self._post(app, user["token"], data)
        assert tk.config.get("ckanext.matolabtheme.banner_top") == "/static/banner_top.svg"
        assert tk.config.get("ckanext.matolabtheme.banner_bottom") == "/static/banner_bottom.svg"
        assert tk.config.get("ckanext.matolabtheme.favicon") == "/static/Logo.svg"
        assert tk.config.get("ckanext.matolabtheme.attribution_logo") == "/static/Logo.svg"

    def test_save_external_url(self, app):
        """An external https:// URL must be saved as-is."""
        user = factories.SysadminWithToken(name="test_sysadmin")
        data = self._base_data()
        data["ckanext.matolabtheme.banner_top"] = "https://example.com/my-banner.png"
        self._post(app, user["token"], data)
        assert tk.config.get("ckanext.matolabtheme.banner_top") == "https://example.com/my-banner.png"
