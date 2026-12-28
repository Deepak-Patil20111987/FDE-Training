import pytest

from sdc.mcp_servers.ssi_lookup.server import mcp as ssi_mcp
from sdc.mcp_servers.trade_lookup.server import get_trade
from sdc.mcp_servers.trade_lookup.server import mcp as trade_mcp


def test_get_trade_found_and_missing():
    assert get_trade("T-100001")["isin"] == "US0378331005"
    assert get_trade("T-999")["error"] == "not_found"


@pytest.mark.anyio
@pytest.mark.parametrize(("server", "tool"), [(trade_mcp, "get_trade"), (ssi_mcp, "get_ssi")])
async def test_tools_are_registered_with_descriptions(server, tool):
    tools = {t.name: t for t in await server.list_tools()}
    assert tool in tools
    assert len(tools[tool].description or "") > 50


@pytest.fixture
def anyio_backend():
    return "asyncio"
