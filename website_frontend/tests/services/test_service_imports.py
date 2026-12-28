import importlib
import sys

import pytest

SERVICE_MODULES = (
    "website_frontend.services.featured_service",
    "website_frontend.services.profile_service",
    "website_frontend.services.social_links_service",
    "website_frontend.services.schedule_service",
    "website_frontend.services.live_service",
)


@pytest.mark.parametrize("module_name", SERVICE_MODULES)
def test_service_import_does_not_create_provider_clients(
    monkeypatch: pytest.MonkeyPatch, module_name: str
) -> None:
    import website_frontend.integrations.configcat as configcat_integration
    import website_frontend.integrations.supabase as supabase_integration

    def fail_create_client(*args: object, **kwargs: object) -> None:
        raise AssertionError("Supabase client created at import time")

    def fail_configcat_get(*args: object, **kwargs: object) -> None:
        raise AssertionError("ConfigCat client created at import time")

    monkeypatch.setattr(
        supabase_integration.SupabaseAPI, "SUPABASE_URL", "https://example.co"
    )
    monkeypatch.setattr(supabase_integration.SupabaseAPI, "SUPABASE_KEY", "key")
    monkeypatch.setattr(supabase_integration, "create_client", fail_create_client)
    monkeypatch.setattr(
        configcat_integration.ConfigCatAPI, "CONFIGCAT_SDK_KEY", "fake-sdk-key"
    )
    monkeypatch.setattr(
        configcat_integration.configcatclient, "get", fail_configcat_get
    )
    package_name, _, attribute = module_name.rpartition(".")
    package = importlib.import_module(package_name)
    if hasattr(package, attribute):
        monkeypatch.setattr(package, attribute, getattr(package, attribute))
    monkeypatch.delitem(sys.modules, module_name, raising=False)

    module = importlib.import_module(module_name)

    assert module is not None
