from vibra.injections.containers import (
    InfrastructureContainer,
    TestInfrastructureContainer,
)

from .helpers import get_public_provider_names


def test_providers_match_when_test_infrastructure_replaces_production() -> None:
    assert get_public_provider_names(TestInfrastructureContainer) == (
        get_public_provider_names(InfrastructureContainer)
    )
