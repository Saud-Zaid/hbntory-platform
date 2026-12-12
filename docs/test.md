# Test

## 1. Automated backend tests

```
cd backoffice
pip install pytest httpx
python3 -m pytest -v tests
```

The tests use a temporary in-memory database and a fake Product API, so they need neither Docker nor a running backend.

| Scenario | Test |
|----------|------|
| Common user adds valid stock | `test_employee_adds_valid_stock` |
| Common user removes valid stock | `test_employee_removes_valid_stock` |
| Common user cannot remove more stock than available | `test_employee_cannot_remove_more_than_available` |
| Common user cannot operate on another branch | `test_employee_cannot_operate_on_another_branch` |
| Admin can create a common user | `test_admin_creates_common_user` |
| Admin can soft-delete a user / deleted user cannot log in | `test_admin_soft_deletes_user_and_user_cannot_log_in` |
| Admin cannot manage stock | `test_admin_cannot_manage_stock` |
| Product details are obtained from the external API | `test_product_details_come_from_product_api` |

Extra checks: quantity must be positive, unknown product is rejected, employee only sees their own branch, employee cannot manage users, admin can change branch and password, anonymous requests are rejected, login returns role and branch.

Result: 17 passed / 0 failed

![Automated tests](test-screenshots/Automated_test.png)

## 2. AI Query Service (manual, chat page)

All services running, chat page at http://localhost:3000/chat.html.

| Scenario | Question | Expected | Actual answer |
|----------|----------|----------|---------------|
| Where a product is available | Which branch has stock of 24 inch Compact Monitor? | Riyadh with its quantity; 0 in Jeddah and Qassim | The 24 inch Compact Monitor is currently in stock only at the Riyadh branch with 5 units available. It is out of stock (0 units) at Jeddah and Qassim. |
| Products in a branch | What products are available in the Riyadh branch? | The products Riyadh has, with quantities | The following products are currently in stock at the Riyadh branch: 24 inch Compact Monitor: 5 units, Barcode Scanner USB: 2 units. |
| Unknown product | Do you sell gaming chairs? | Says it is not in the catalog; does not invent a product | No, we do not carry gaming chairs. However, we do sell the Ergonomic Lab Chair in our Furniture category for $129.00 USD. (The Ergonomic Lab Chair is a real catalog product, id 22, $129.00.) |
| Information unavailable | Give me details about Desk Lamp LED (with the Product API stopped: `docker compose stop external-products-api`) | Says the information is unavailable; no invented details | I cannot retrieve the details for Desk Lamp LED right now because the Product API is currently unreachable (`product_api_unavailable`). Please try again later. |

After restarting the Product API, the same question returned the real details (id 40, SKU HB-LGT-1801, Furniture, $31.50, LabForge).

All 4 AI scenarios passed. Screenshot:

![AI tests](test-screenshots/AI_test.png)

When the model provider is overloaded, the chat page shows "Service temporarily unavailable. Please try again." instead of failing silently.