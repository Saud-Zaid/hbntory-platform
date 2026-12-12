import os

import httpx
import psycopg
from psycopg.rows import dict_row
from mcp.server import MCPServer

PRODUCT_API_URL = os.environ.get("PRODUCT_API_URL", "http://localhost:5000")
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://mcp_reader:change-me@localhost:5432/hbintory_dev"
)
TIMEOUT_SECONDS = 5.0

mcp = MCPServer("hbntory-products")


# ---------------------------------------------------------------- helpers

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


async def query_stock_db(sql: str, params: tuple = ()) -> dict:
    """Run one read-only SELECT and turn every database failure into a clear error dict."""
    try:
        async with await psycopg.AsyncConnection.connect(
            DATABASE_URL, row_factory=dict_row, connect_timeout=5
        ) as conn:
            await conn.set_read_only(True)
            async with conn.cursor() as cur:
                await cur.execute(sql, params)
                return {"rows": await cur.fetchall()}
    except psycopg.Error:
        return {
            "error": "stock_db_unavailable",
            "message": "The stock database is unreachable or rejected the query.",
        }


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


# ---------------------------------------------------------------- product tools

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

    products = [summarize(p) for p in data["results"]]
    result = {
        "total_matching": data["count"],
        "returned": len(products),
        "products": products,
    }
    if len(products) < data["count"]:
        result["note"] = (
            "Only part of the catalog is shown. "
            "Narrow with query or category, or raise limit."
        )
    return result



@mcp.tool()
async def get_product_details(product_id: str) -> dict:
    """Get the full details of ONE product.

    `product_id` can be the numeric id (for example "4") or the SKU (for example "HB-LAP-1001").
    """
    data = await call_product_api(f"/api/v1/products/{product_id}")
    if "error" in data:
        data["product_id"] = product_id
    return data


# ---------------------------------------------------------------- stock tools (read-only)

@mcp.tool()
async def get_product_stock(product_id: int) -> dict:
    """Show how many units of ONE product every branch has.

    `product_id` is the numeric product id (find it with list_products first).
    Branches with 0 units are included, so you can say where it is out of stock.
    """
    product = await call_product_api(f"/api/v1/products/{product_id}")
    if "error" in product:
        product["product_id"] = product_id
        return product

    data = await query_stock_db(
        """
        SELECT b.name AS branch, COALESCE(s.quantity, 0) AS quantity
        FROM branches b
        LEFT JOIN stock s ON s.branch_id = b.id AND s.product_id = %s
        ORDER BY quantity DESC, b.name
        """,
        (product_id,),
    )
    if "error" in data:
        return data
    return {
        "product_id": product_id,
        "name": product["name"],
        "branches": data["rows"],
        "total_units": sum(row["quantity"] for row in data["rows"]),
    }


@mcp.tool()
async def get_branch_stock(branch_name: str) -> dict:
    """List the products that are currently in stock (quantity > 0) in ONE branch.

    Branch names are stored in English, for example "Riyadh", "Jeddah" or "Qassim".
    If the name is unknown, the result lists the available branch names.
    """
    branches = await query_stock_db("SELECT id, name FROM branches ORDER BY name")
    if "error" in branches:
        return branches

    match = next(
        (b for b in branches["rows"] if b["name"].lower() == branch_name.strip().lower()),
        None,
    )
    if match is None:
        return {
            "error": "unknown_branch",
            "branch_name": branch_name,
            "available_branches": [b["name"] for b in branches["rows"]],
        }

    data = await query_stock_db(
        "SELECT product_id, quantity FROM stock WHERE branch_id = %s AND quantity > 0 ORDER BY product_id",
        (match["id"],),
    )
    if "error" in data:
        return data

    products = []
    for row in data["rows"]:
        details = await call_product_api(f"/api/v1/products/{row['product_id']}")
        products.append({
            "product_id": row["product_id"],
            "name": None if "error" in details else details["name"],
            "quantity": row["quantity"],
        })
    return {"branch": match["name"], "products": products}


@mcp.tool()
async def check_shopping_list(items: list[dict[str, int]]) -> dict:
    """Check which branch can fulfil a whole shopping list.

    `items` is a list like [{"product_id": 4, "quantity": 3}, {"product_id": 37, "quantity": 2}]
    using numeric product ids (find them with list_products first).
    Returns the branches that have EVERY item in the requested quantity,
    and for every branch exactly what is missing.
    """
    wanted: dict[int, int] = {}
    for item in items:
        product_id = item.get("product_id")
        quantity = item.get("quantity")
        if product_id is None or quantity is None or quantity <= 0:
            return {
                "error": "invalid_item",
                "message": "Each item needs a product_id and a positive quantity.",
                "item": item,
            }
        wanted[product_id] = wanted.get(product_id, 0) + quantity

    data = await query_stock_db(
        """
        SELECT b.name AS branch, s.product_id, s.quantity
        FROM branches b
        LEFT JOIN stock s ON s.branch_id = b.id AND s.product_id = ANY(%s)
        """,
        (list(wanted),),
    )
    if "error" in data:
        return data

    stock_by_branch: dict[str, dict[int, int]] = {}
    for row in data["rows"]:
        have = stock_by_branch.setdefault(row["branch"], {})
        if row["product_id"] is not None:
            have[row["product_id"]] = row["quantity"]

    per_branch = []
    for branch, have in stock_by_branch.items():
        missing = [
            {"product_id": pid, "requested": qty, "available": have.get(pid, 0)}
            for pid, qty in wanted.items()
            if have.get(pid, 0) < qty
        ]
        per_branch.append({"branch": branch, "can_fulfil_all": not missing, "missing": missing})

    return {
        "requested": [{"product_id": pid, "quantity": qty} for pid, qty in wanted.items()],
        "branches_that_can_fulfil_all": [b["branch"] for b in per_branch if b["can_fulfil_all"]],
        "per_branch": per_branch,
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8001)
