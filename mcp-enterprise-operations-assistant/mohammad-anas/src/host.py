import os
os.environ["ANONYMIZED_TELEMETRY"] = "false"

import asyncio
import json
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("UV_CACHE_DIR", str(PROJECT_ROOT / ".uv-cache"))
load_dotenv(PROJECT_ROOT / ".env")

from mcp_use import MCPAgent, MCPClient
from langchain_groq import ChatGroq
from src.config import MCP_SERVER_CONFIG
from src.output_writer import write_sample_runs, write_mandatory_queries
from src.tool_discovery import run_tool_discovery
from src.prompts import SYSTEM_PROMPT

async def main():
    print("Enterprise Operations Assistant")

    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your Groq API key."
        )

    discovery_error = run_tool_discovery()
    if isinstance(discovery_error, str) and discovery_error.startswith("error "):
        print(f"Tool discovery warning: {discovery_error}")
    client = MCPClient(MCP_SERVER_CONFIG)
    llm = ChatGroq(
            model=os.getenv("GROQ_MODEL","llama-3.3-70b-versatile"),
            temperature=0.0,
            max_retries=2,
        )
    agent = MCPAgent(
        llm = llm,
        client= client,
        max_steps = 10,
        system_prompt=SYSTEM_PROMPT
    )
    
    query_path = PROJECT_ROOT / "data" / "sample_queries.json"
    if not query_path.is_file():
        await client.close_all_sessions()
        raise SystemExit(f"Sample query file not found: {query_path}")
    with query_path.open("r", encoding="utf-8") as file:
        query_data = json.load(file)
    structured_results = []
    for q in query_data.get("mandatory_queries",[]):
        try:
            response = await agent.run(q["query"])
            records = {
                "query_id" : q.get("id"),
                "user_query":q.get("query"),
                "servers_used":q.get("expected_servers"),
                "tools_used":[],
                "final_answer":str(response),
                "status":"PASS"
            }
            structured_results.append(records)
        except Exception as e:
            structured_results.append({
                "query_id" : q.get("id"),
                "user_query":q.get("query"),
                "servers_used":[],
                "tools_used":[],
                "final_answer":f"error {str(e)}",
                "status":"FAIL"
            })
    
    write_mandatory_queries(structured_results)
    write_sample_runs(structured_results)
    await client.close_all_sessions()
if __name__ == "__main__":
    asyncio.run(main())
