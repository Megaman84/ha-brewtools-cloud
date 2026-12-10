"""Integration constants."""

DOMAIN = "brewtools_cloud"
API_URL = "https://api.brewtools.cloud/v1"
SUPPORTED_TYPES = frozenset({"fcs-fermentation", "fcs-brewing", "btos"})
INTERVALS = {"fcs_interval": 30, "btos_active_interval": 5, "idle_interval": 60}

