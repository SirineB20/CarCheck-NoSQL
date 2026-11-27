from cassandra.cluster import Cluster, Session
from backend.config import CASSANDRA_HOST, CASSANDRA_PORT, CASSANDRA_KEYSPACE

_cluster: Cluster | None = None
_session: Session | None = None


def get_cassandra_session() -> Session:
    global _cluster, _session
    if _session is None:
        _cluster = Cluster([CASSANDRA_HOST], port=CASSANDRA_PORT, connect_timeout=10)
        _session = _cluster.connect(CASSANDRA_KEYSPACE)
    return _session


def check_cassandra() -> bool:
    session = get_cassandra_session()
    session.execute("SELECT key FROM system.local")
    return True


def close_cassandra() -> None:
    global _cluster, _session
    if _session is not None:
        _session.shutdown()
        _session = None
    if _cluster is not None:
        _cluster.shutdown()
        _cluster = None
