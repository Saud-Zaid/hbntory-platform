# Backoffice database

PostgreSQL stores users, branches, and stock counts. The Backoffice maps these tables with SQLAlchemy in [models.py](../backoffice/models.py). The external Product API owns product names, descriptions, prices, and metadata. Local stock rows store the external product ID.

[Mermaid ERD source](database.mmd) · [PNG export](database.png)

| Table | Columns | Constraints |
| --- | --- | --- |
| `branches` | `id` integer, `name` string | Primary key on `id`. Name is required |
| `users` | `id` integer, `username` string, `password_hash` string, `role` string, `branch_id` nullable integer, `is_active` boolean | Primary key on `id`. Username is unique. Branch references `branches.id`. The role/branch check requires one branch for an employee and a null branch for an admin. The ORM defaults `is_active` to true |
| `stock` | `branch_id` integer, `product_id` integer, `quantity` integer | Composite primary key on `(branch_id, product_id)`. Branch references `branches.id`. Quantity is required and must be zero or greater |

A branch can have multiple employees and multiple stock rows. A given product can have independent quantities at different branches. The ORM exposes each relationship in both directions through `Branch.users` and `User.branch`, and through `Branch.stock_items` and `Stock.branch`. The standard seed and user-creation flow yield one administrator. The database role/branch check governs role and branch assignment at row level.

## Initialization

[init_db.py](../backoffice/init_db.py) creates missing tables from the ORM metadata for local development. [seed.py](../backoffice/seed.py) creates the `admin` account using an interactively supplied password, adds Riyadh, Jeddah, and Qassim, and fills missing sample stock rows. Re-running the seed preserves existing records. Add employee accounts using the admin interface.

| Branch | Product IDs and quantities |
| --- | --- |
| Riyadh | 4 × 5 units, 37 × 2 units |
| Jeddah | 3 × 2 units, 29 × 6 units |
| Qassim | 13 × 8 units, 40 × 4 units |

The [setup guide](../README.md#local-setup) covers the seed and grants the MCP database role read access to the two inventory tables.

## Validation

| Rule | Enforcement |
| --- | --- |
| A common user belongs to one valid branch | PostgreSQL role/branch check and foreign key. The admin API checks the branch on create and reassignment |
| A stock operation targets the authenticated employee's branch | The Backoffice derives the branch from the current database user and filters by branch and product |
| A stock change uses a positive integer | The request schema validates the quantity before the endpoint runs |
| Available stock stays at or above zero | The remove handler rejects insufficient stock. PostgreSQL also enforces `quantity >= 0` |
| A newly added stock row references a catalog item | The add handler checks the Product API before inserting the row. Subsequent adjustments work against the existing branch-stock row |
| A deleted user is preserved | The admin API sets `is_active` to false. Authentication rejects that user, and the stock records remain associated with their branches |
