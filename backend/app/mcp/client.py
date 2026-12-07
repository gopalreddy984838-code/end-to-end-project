"""Lazy, configurable MCP adapter with spans around discovery and tool execution."""
import logging
import time
from app.core.config import get_settings
from app.core.observability import observe_span, record_event

logger = logging.getLogger(__name__)
_client = None
_tools = None

async def get_mcp_tools():
    global _client, _tools
    settings = get_settings()
    if not settings.enable_external_mcp:
        return []
    if _tools is None:
        with observe_span("mcp.discover_tools"):
            from langchain_mcp_adapters.client import MultiServerMCPClient
            servers = {}
            if settings.tavily_api_key:
                servers["tavily"] = {"transport":"streamable_http", "url":f"https://mcp.tavily.com/mcp/?tavilyApiKey={settings.tavily_api_key}"}
            if settings.mcp_aviation_command:
                servers["aviationstack"] = {"transport":"stdio", "command":settings.mcp_aviation_command, "args":[x.strip() for x in settings.mcp_aviation_args.split(",") if x.strip()], "env":{"AVIATION_STACK_API_KEY":settings.aviation_stack_api_key}}
            if settings.openweather_api_key and settings.mcp_weather_command:
                servers["weather"] = {"transport":"stdio", "command":settings.mcp_weather_command, "args":[x.strip() for x in settings.mcp_weather_args.split(",") if x.strip()], "env":{"OPENWEATHER_API_KEY":settings.openweather_api_key}}
            if not servers:
                return []
            _client = MultiServerMCPClient(servers)
            _tools = await _client.get_tools()
            record_event("mcp.tools.discovered", count=len(_tools), servers=list(servers))
    return _tools

async def call_mcp_tool(name: str, args: dict | None = None):
    started = time.perf_counter()
    # Tool arguments can contain location and personal travel data: do not capture by default.
    with observe_span("mcp.tool.call", input_data=args, metadata={"mcp.tool": name}):
        tools = await get_mcp_tools()
        tool = next((item for item in tools if item.name == name), None)
        if tool is None:
            record_event("mcp.tool.unavailable", tool=name)
            raise ValueError(f"MCP tool '{name}' is not configured or unavailable")
        try:
            result = await tool.ainvoke(args or {})
            record_event("mcp.tool.completed", tool=name, duration_ms=round((time.perf_counter()-started)*1000))
            return result
        except Exception:
            logger.exception("MCP tool execution failed: %s", name)
            record_event("mcp.tool.failed", tool=name)
            raise

async def safe_tool_call(name: str, args: dict | None = None):
    try:
        return await call_mcp_tool(name, args)
    except Exception as exc:
        logger.warning("MCP tool %s unavailable: %s", name, type(exc).__name__)
        return {"available": False, "message": f"Live {name} data is currently unavailable."}
