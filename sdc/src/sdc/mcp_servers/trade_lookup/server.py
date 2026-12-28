"""Read-only trade lookup MCP server (increment 2.7).

Run over stdio: uv run python -m sdc.mcp_servers.trade_lookup.server
TODO(2.7): call the mock trade-capture REST service instead of the local JSON file.
"""

from typing import Any

from mcp.server.mcpserver import MCPServer

from sdc.data import load_trades

mcp = MCPServer(
    "trade-lookup",
    instructions="Read-only access to booked trades from trade capture. Cannot change any trade.",
)


@mcp.tool()
def get_trade(trade_id: str) -> dict[str, Any]:
    """Return the booked trade for an exact trade ID, for example 'T-100001'.

    Fields: trade_id, isin, side, quantity, price, currency, trade_date, settlement_date,
    counterparty_id, accounts. Returns {"error": "not_found"} if there is no such trade.
    Use this to compare the firm's record with a counterparty confirmation.
    """
    return load_trades().get(trade_id, {"error": "not_found", "trade_id": trade_id})


if __name__ == "__main__":
    mcp.run()
