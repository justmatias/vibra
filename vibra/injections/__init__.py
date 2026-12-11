from vibra.utils import Settings

from .container import ProductionContainer, TestContainer

container = TestContainer() if Settings.ENVIRONMENT == "testing" else ProductionContainer()

__all__ = ["ProductionContainer", "TestContainer", "container"]
