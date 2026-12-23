"""Team Standard: tests for UI components states"""
from apps.trip_monitor_auto.ui.components import render_kpi_card, render_trend_table


def test_kpi_card_loading_empty_error_ok():
    loading = render_kpi_card('Trips', None, loading=True)
    assert loading['state'] == 'LOADING'

    empty = render_kpi_card('Trips', None, loading=False)
    assert empty['state'] == 'EMPTY'

    err = render_kpi_card('Trips', None, error=Exception('boom'))
    assert err['state'] == 'ERROR'
    assert 'boom' in err['message']

    ok = render_kpi_card('Trips', 4.5)
    assert ok['state'] == 'OK'
    assert ok['status'] in ('good','warning','critical')


def test_trend_table_states():
    l = render_trend_table(None, loading=True)
    assert l['state'] == 'LOADING'

    e = render_trend_table([], loading=False)
    assert e['state'] == 'EMPTY'

    err = render_trend_table(None, error=Exception('x'))
    assert err['state'] == 'ERROR'

    rows = [{'label': 'a', 'value': 0.5}, {'label': 'b', 'value': 5.0}]
    ok = render_trend_table(rows)
    assert ok['state'] == 'OK'
    assert ok['rows'][0]['status'] in ('critical','warning','good')
