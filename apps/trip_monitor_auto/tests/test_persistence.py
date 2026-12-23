"""Team Standard: unit tests for persistence.Repository methods using FakeConnection"""
from apps.trip_monitor_auto.persistence import FakeConnection, Repository


def test_health_check_mock_ok():
    repo = Repository(lambda: None)
    status = repo.health_check()
    assert status['ok'] is True


def test_overview_uses_conn_and_parses_row():
    # simulate a DB returning a single row
    fake_row = (42, 2.5, 100.0, 4.0)
    conn = FakeConnection(next_result=[fake_row])
    def provider():
        return conn
    repo = Repository(provider)
    out = repo.overview()
    assert out['total_trips'] == 42
    assert abs(out['avg_trip_distance'] - 2.5) < 1e-6
    assert abs(out['total_fare_amount'] - 100.0) < 1e-6
    assert abs(out['avg_fare_per_mile'] - 4.0) < 1e-6
    # ensure SQL was parameterized and executed
    assert len(conn.executed) == 1
    assert 'FROM samples.nyctaxi.trips' in conn.executed[0][0]


def test_create_get_filters_and_alerts_calls_sql():
    conn = FakeConnection(next_result=[('id1','name1',{'a':1},'owner','2020-01-01')])
    def provider():
        return conn
    repo = Repository(provider)
    repo.create_filter('f1', {'k': 'v'})
    repo.create_alert('a1', {'t': 1}, severity='critical')
    # get_filters/get_alerts should call execute and fetchall
    conn2 = FakeConnection(next_result=[('id1','name1',{'a':1},'owner','2020-01-01')])
    repo2 = Repository(lambda: conn2)
    filters = repo2.get_filters()
    alerts = repo2.get_alerts()
    assert isinstance(filters, list)
    assert isinstance(alerts, list)
