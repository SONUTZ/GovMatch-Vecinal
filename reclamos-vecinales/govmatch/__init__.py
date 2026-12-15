"""GovMatch Vecinal: recuperación trazable y recomendaciones con evidencia."""
from .data import load_data, find_data_root, default_challenge
from .engine import GovMatch, MunicipalityProfile
__all__=['load_data','find_data_root','default_challenge','GovMatch','MunicipalityProfile']
