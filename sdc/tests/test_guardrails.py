import logging

from sdc.guardrails import RedactingFilter, redact


def test_redacts_long_account_numbers():
    assert redact("acct 40011122233344 ok") == "acct ****3344 ok"


def test_redacts_iban():
    assert "GB29NWBK60161331926819" not in redact("pay GB29NWBK60161331926819")


def test_leaves_trade_ids_and_prices_alone():
    text = "T-100001 price 101.52 qty 50,000"
    assert redact(text) == text


def test_logging_filter_masks_args(caplog):
    logger = logging.getLogger("sdc.test")
    logger.addFilter(RedactingFilter())
    with caplog.at_level(logging.INFO, logger="sdc.test"):
        logger.info("account %s", "40011122233344")
    assert "40011122233344" not in caplog.text
