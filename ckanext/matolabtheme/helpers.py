from ckan.common import config
import ckan.plugins.toolkit as toolkit
import urllib.request, json, os
from typing import Union, Any
from markupsafe import Markup
from ckan.lib.helpers import _link_to, _link_active

CONTACT_URL = os.environ.get("CKANINI__CKANEXT__MATOLABTHEME__CONTACT_URL", "/about")


def parent_site_url():
    """
    Return the URL of the parent site (eg, if this instance
    is running in a CKAN + CMS config). Returns the setting
    ckan.parent_site_url, or value of h.url('home') if that
    setting is missing
    """
    return toolkit.h.url("home")


def contact_url():
    return CONTACT_URL


def custom_build_nav_main(
    *args: Union[
        tuple[str, str],
        tuple[str, str, list[str]],
        tuple[str, str, list[str], str],
    ]
) -> Markup:
    """Build a set of menu items.

    Outputs ``<li><a href="...">title</a></li>``

    :param args: tuples of (menu type, title) eg ('login', _('Login')).
        Third item specifies controllers which should be used to
        mark link as active.
        Fourth item specifies auth function to check permissions against.
    :type args: tuple[str, str, Optional[list], Optional[str]]

    :rtype: str
    """
    output: Markup = toolkit.h.literal("")
    for item in args:
        padding: Any = (None,) * 4
        menu_item, title, highlight_controllers, auth_function = (item + padding)[:4]
        if auth_function and not toolkit.h.check_access(auth_function):
            continue
        output += _make_nav_item(
            menu_item, title, highlight_controllers=highlight_controllers
        )
    return output


def _make_nav_item(menu_item: str, title: str, **kw: Any) -> Markup:
    """build a navigation item used for example breadcrumbs

    outputs <li><a href="..."></i> title</a></li>

    :param menu_item: the name of the defined menu item defined in
    config/routing as the named route of the same name
    :type menu_item: string
    :param title: text used for the link
    :type title: string
    :param **kw: additional keywords needed for creating url eg id=...

    :rtype: HTML literal

    This function is called by wrapper functions.
    """
    controller, action = menu_item.split(".")
    item = {"action": action, "controller": controller}
    item.update(kw)
    active = _link_active(item)
    # Remove highlight controllers so that they won't appear in generated urls.
    item.pop("highlight_controllers", False)

    link = _link_to(
        title, menu_item, suppress_active_class=True, class_="nav-link", **item
    )
    if active:
        return (
            toolkit.h.literal('<li class="nav-item active">')
            + link
            + toolkit.h.literal("</li>")
        )
    return (
        toolkit.h.literal('<li class="nav-item active">')
        + link
        + toolkit.h.literal("</li>")
    )


def theme_config(key: str, default: Any = None) -> Any:
    """Read a ckanext.matolabtheme.* option from the CKAN config.

    Since CKAN 2.12 the ``config`` object inside Jinja templates is the Flask
    config, which no longer contains CKAN options. Use this helper instead.
    """
    return toolkit.config.get("ckanext.matolabtheme." + key, default)


MIDNIGHT_BLUE_TEMPLATES = "templates-midnight-blue"


def is_midnight_blue() -> bool:
    """True when CKAN runs with the opt-in midnight-blue theme
    (``ckan.base_templates_folder = templates-midnight-blue``)."""
    return toolkit.config.get("ckan.base_templates_folder") == MIDNIGHT_BLUE_TEMPLATES


def admin_uploads_enabled() -> bool:
    """Return True when admin image uploads are configured.

    CKAN 2.12 added an optional storage_type argument to uploads_enabled().
    Older versions accept no arguments. This wrapper handles both.
    """
    h = toolkit.h
    try:
        return h.uploads_enabled("admin")
    except TypeError:
        return h.uploads_enabled()


def get_helpers():
    return {
        "theme_config": theme_config,
        "parent_site_url": parent_site_url,
        "custom_build_nav_main": custom_build_nav_main,
        "contact_url": contact_url,
        "matolabtheme_is_midnight_blue": is_midnight_blue,
        "matolabtheme_admin_uploads_enabled": admin_uploads_enabled,
    }
