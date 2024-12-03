from app.constants import NetworkProviderEnum
from app.core.database import get_db_session
from app.models import NetworkPrefixModel

NETWORK_PREFIXES = {
    NetworkProviderEnum.telecel.value: ["020", "050"],
    NetworkProviderEnum.mtn.value: ["024", "025", "029", "053", "054", "055", "059"],
    NetworkProviderEnum.airtel_tigo.value: ["026", "027", "056", "057"],
}


def seed_network_prefixes(db_session):
    for provider, prefixes in NETWORK_PREFIXES.items():
        for prefix in prefixes:
            if not NetworkPrefixModel.get_network_prefix(prefix):
                db_session.add(NetworkPrefixModel(name=provider, prefix=prefix))
                db_session.commit()
    return None


def run_seed():
    with get_db_session() as db_session:
        seed_network_prefixes(db_session)
    return None
