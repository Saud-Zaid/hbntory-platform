# Backoffice authentication, authorization, and UI

## Login and protected requests

1. The frontend sends the username and password to `POST /login`.
2. The Backoffice looks up the user, checks `is_active`, and verifies the password against the stored hash. Invalid credentials and inactive accounts receive the same 401 response.
3. The API signs a JWT with HS256 using the configured `JWT_SECRET_KEY`. The `sub` claim contains the user ID as a string and `exp` sets a 30-minute expiration.
4. The frontend uses the returned `role` to choose the page and displays the employee's `branch_name` on the stock page. It sends the token as `Authorization: Bearer <access_token>` on protected requests.
5. The Backoffice verifies the signature and expiration, requires `sub` and `exp`, and looks up the current user by ID. The role and branch used for authorization come from the current database record. Deactivating a user blocks later requests made with that user's existing token.

JWT fits the REST interface because the browser can attach the same signed credential to independent requests. The service can validate it without maintaining a server-side session store. Current account status and permissions still come from PostgreSQL. A signed token remains valid until expiry while the user remains active, so a stolen token can be replayed until it expires or the account is deactivated.

## Password hashing

The Backoffice uses `pwdlib` with **Argon2id**. The seed and the admin create/password-change flows pass the password to `hasher.hash()` and persist the encoded result in `users.password_hash`. The encoded hash contains the salt and algorithm parameters. At login, `hasher.verify()` uses those values to verify the submitted password. API responses omit the hash.

Argon2id requires configurable time and memory for each attempt, and a unique salt makes precomputed guesses impractical across accounts. Plain SHA-256 alone is designed for fast hashing and lets an attacker try many password guesses quickly if password hashes are exposed.

## Backend authorization

| Action | Admin | Employee |
| --- | --- | --- |
| List branches for account management | Allowed | Forbidden |
| List, create, and update employee accounts | Allowed | Forbidden |
| Change an employee's password or branch | Allowed | Forbidden |
| Deactivate or reactivate an employee | Allowed | Forbidden |
| List and consult available stock | Forbidden | Assigned branch only |
| Add or remove stock | Forbidden | Assigned branch only |

FastAPI dependencies in [auth.py](../backoffice/auth.py) check authentication and role before protected handlers run. Stock handlers in [users.py](../backoffice/users.py) use the employee's database branch. The same rules apply to requests sent directly to the API.

## UI and REST

The Backoffice uses static HTML/CSS/JavaScript with the FastAPI REST backend. This keeps the pages simple and allows the UI and API to run separately in development. CORS permits the local Backoffice frontend at `http://localhost:8080`. The stock page shows the employee's branch, displays product IDs, names, prices and quantities, and lets employees filter the available rows and adjust stock. Its buttons operate on displayed rows. The add API also supports a catalog product that has no stock row in the branch yet. The admin page fetches the branches for its dropdown and displays account management actions.

See [API contracts](contracts.md) for request and response examples.
