import pytest


@pytest.mark.django_db
def test_report_for_seeded_generator(client):
    from django.core.management import call_command

    call_command("loaddata", "seed.json")
    data = client.get("/fuel/generators/2/report/").json()
    assert data["low_fuel"] is True
    assert len(data["sudden_drops"]) == 1


@pytest.mark.django_db
def test_report_missing_generator_returns_404(client):
    assert client.get("/fuel/generators/999/report/").status_code == 404
