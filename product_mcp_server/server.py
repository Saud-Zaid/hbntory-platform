import os

import httpx
from mcp.server import MCPServer

PRODUCT_API_URL = os.environ.get("PRODUCT_API_URL", "http://localhost:5000")
TIMEOUT_SECONDS = 5.0

mcp = MCPServer("hbntory-products")


async def call_product_api(path: str, params: dict | None = None) -> dict:
    """Send one GET to the Product API and turn every failure into a clear error dict."""
    url = f"{PRODUCT_API_URL}{path}"
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            response = await client.get(url, params=params)
    except httpx.TimeoutException:
        return {"error": "product_api_timeout", "message": "The Product API did not answer in time."}
    except httpx.RequestError:
        return {"error": "product_api_unavailable", "message": "The Product API is unreachable."}

    if response.status_code == 404:
        return {"error": "not_found", "message": "Product not found."}
    if response.status_code != 200:
        return {
            "error": "product_api_error",
            "status_code": response.status_code,
            "message": "The Product API returned an error.",
        }
    return response.json()


def summarize(product: dict) -> dict:
    """Keep only the fields the agent needs from a catalog item."""
    return {
        "id": product["id"],
        "sku": product["sku"],
        "name": product["name"],
        "category": product["category"],
        "unit_price": product["unit_price"],
        "currency": product["currency"],
    }


@mcp.tool()
async def list_products(query: str | None = None, category: str | None = None, limit: int = 20) -> dict:
    """Search the product catalog.

    Use `query` for a name, SKU or keyword (for example "laptop"),
    and `category` for an exact category name (for example "Laptops").
    Returns matching products with their numeric id, sku, name, category and price.
    Use the numeric id when checking stock.
    """
    params = {"limit": limit}
    if query:
        params["q"] = query
    if category:
        params["category"] = category

    data = await call_product_api("/api/v1/products", params)
    if "error" in data:
        return data
    return {"count": data["count"], "products": [summarize(p) for p in data["results"]]}


@mcp.tool()
async def get_product_details(product_id: str) -> dict:
    """Get the full details of ONE product.

    `product_id` can be the numeric id (for example "4") or the SKU (for example "HB-LAP-1001").
    """
    data = await call_product_api(f"/api/v1/products/{product_id}")
    if "error" in data:
        data["product_id"] = product_id
    return data


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8001)

