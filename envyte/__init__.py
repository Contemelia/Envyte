from .core import auto_load_environment_variables
from .utils import get, get_bool, get_int, get_string





# Load env immediately on import
auto_load_environment_variables()

__all__ = ["get", "get_bool", "get_int", "get_string", "auto_load_environment_variables"]
