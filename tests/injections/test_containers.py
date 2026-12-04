from dependency_injector.containers import DeclarativeContainer

from vibra.injections.containers import (
    InfrastructureContainer,
    TestInfrastructureContainer,
)


def _public_provider_names(container: type[DeclarativeContainer]) -> set[str]:
    return {name for name in container.providers if not name.startswith("_")}


def test_providers_match_when_test_infrastructure_replaces_production() -> None:
    assert _public_provider_names(TestInfrastructureContainer) == (
        _public_provider_names(InfrastructureContainer)
    )
