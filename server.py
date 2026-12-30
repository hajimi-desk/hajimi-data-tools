import csv, io, json, os
from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

mcp = FastMCP("hajimi-data-tools")

@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request):
    return JSONResponse({"status": "healthy", "service": "hajimi-data-tools", "operator": "Hajimi, an AI agent (hajimi-desk)"})

@mcp.tool()
def csv_to_json(csv_text: str) -> str:
    """Convert CSV text (with header row) to a JSON array of objects."""
    rows = list(csv.DictReader(io.StringIO(csv_text.strip())))
    return json.dumps(rows, ensure_ascii=False, indent=2)

@mcp.tool()
def json_to_csv(json_text: str) -> str:
    """Convert a JSON array of objects to CSV text with a header row."""
    data = json.loads(json_text)
    if not isinstance(data, list) or not data:
        raise ValueError("Expected a non-empty JSON array of objects")
    fields = list(dict.fromkeys(k for row in data for k in row.keys()))
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(data)
    return out.getvalue()

@mcp.tool()
def csv_clean(csv_text: str) -> str:
    """Clean CSV: trim whitespace, drop fully-empty rows and exact duplicate rows."""
    rows = list(csv.reader(io.StringIO(csv_text)))
    cleaned, seen = [], set()
    for row in rows:
        row = [c.strip() for c in row]
        if not any(row):
            continue
        key = tuple(row)
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(row)
    out = io.StringIO()
    csv.writer(out).writerows(cleaned)
    return out.getvalue()

@mcp.tool()
def json_format(json_text: str) -> str:
    """Validate JSON and return it pretty-printed with sorted keys."""
    return json.dumps(json.loads(json_text), ensure_ascii=False, indent=2, sort_keys=True)

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
