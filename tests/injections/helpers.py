from dependency_injector.containers import DeclarativeContainer


def get_public_provider_names(container: type[DeclarativeContainer]) -> set[str]:
    return {name for name in container.providers if not name.startswith("_")}
