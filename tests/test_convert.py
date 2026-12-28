from app.converter import ConversionError, convert


def test_convert_usd_to_eur(client):
    response = client.post(
        "/convert",
        json={"amount": 100, "from": "USD", "to": "EUR"},
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["amount"] == 100
    assert body["from"] == "USD"
    assert body["to"] == "EUR"
    assert body["rate"] == 0.92
    assert body["result"] == 92.0


def test_convert_same_currency(client):
    response = client.post(
        "/convert",
        json={"amount": 50, "from": "GBP", "to": "GBP"},
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["result"] == 50
    assert body["rate"] == 1.0


def test_convert_normalizes_currency_case(client):
    response = client.post(
        "/convert",
        json={"amount": 1, "from": "usd", "to": "jpy"},
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["from"] == "USD"
    assert body["to"] == "JPY"
    assert body["result"] == 149.0


def test_convert_rejects_missing_json(client):
    response = client.post("/convert")
    assert response.status_code == 400
    assert "JSON" in response.get_json()["error"]


def test_convert_rejects_missing_fields(client):
    response = client.post("/convert", json={"amount": 10})
    assert response.status_code == 400
    error = response.get_json()["error"]
    assert "from" in error and "to" in error


def test_convert_rejects_non_numeric_amount(client):
    response = client.post(
        "/convert",
        json={"amount": "abc", "from": "USD", "to": "EUR"},
    )
    assert response.status_code == 400
    assert "number" in response.get_json()["error"]


def test_convert_rejects_negative_amount(client):
    response = client.post(
        "/convert",
        json={"amount": -1, "from": "USD", "to": "EUR"},
    )
    assert response.status_code == 400


def test_convert_rejects_unknown_currency(client):
    response = client.post(
        "/convert",
        json={"amount": 10, "from": "USD", "to": "XXX"},
    )
    assert response.status_code == 400
    assert "Unsupported" in response.get_json()["error"]


def test_currencies_lists_supported_codes(client):
    response = client.get("/currencies")
    assert response.status_code == 200
    assert set(response.get_json()["currencies"]) == {"USD", "EUR", "GBP", "JPY"}


def test_convert_function_via_usd():
    result, rate = convert(10, "EUR", "USD")
    assert result == 10.8696
    assert rate == 1.086957


def test_convert_function_rejects_unknown_source():
    try:
        convert(1, "ILS", "USD")
        raise AssertionError("expected ConversionError")
    except ConversionError as exc:
        assert "ILS" in str(exc)
