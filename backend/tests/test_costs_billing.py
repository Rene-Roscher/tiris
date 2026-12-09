"""The billing year starts after the latest reading from a yearly bill; own readings only refine the forecast."""
import os
from datetime import date

import pytest
from conftest import reset_database
from psycopg_pool import ConnectionPool

from tiris import costs, db

URL = os.environ.get("TIRIS_TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="needs TIRIS_TEST_DATABASE_URL")


@pytest.fixture
def pool():
    reset_database(URL)
    db.migrate(URL)
    p = ConnectionPool(URL, min_size=1, max_size=2, open=True)
    yield p
    p.close()


def billing_of(pool, today):
    with pool.connection() as con:
        mid = con.execute("SELECT id FROM meters").fetchone()[0]
        return costs.compute(con, mid, today=today)["billing"]


def setup_meter(pool, readings):
    with pool.connection() as con:
        mid = con.execute("INSERT INTO meters (kind, name) VALUES ('electricity', 'E') RETURNING id").fetchone()[0]
        con.execute("INSERT INTO tariffs (meter_id, valid_from, energy_ct_net, base_eur_year_net) "
                    "VALUES (%s, '2025-01-01', 25, 120)", (mid,))
        for day, value, est, bill in readings:
            con.execute("INSERT INTO meter_readings (meter_id, day, value, estimated, billing) "
                        "VALUES (%s, %s, %s, %s, %s)", (mid, day, value, est, bill))


def test_own_reading_does_not_start_a_billing_year(pool):
    setup_meter(pool, [(date(2025, 5, 12), 10000, False, True), (date(2025, 11, 29), 11250, False, False)])
    b = billing_of(pool, today=date(2025, 12, 9))
    assert b["start"] == "2025-05-13"                 # day after the bill reading, not after the photo
    # the photo's 1,250 kWh are counted as measured; only the 10 days after it are projected
    assert b["kwh_so_far"] >= 1250
    assert b["kwh_so_far_measured"] is False          # measured only up to the photo, not up to yesterday

