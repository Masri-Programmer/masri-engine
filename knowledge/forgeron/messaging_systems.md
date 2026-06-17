# Forgeron Messaging / Toast / Hint Systems

## Context
Observed during: Analysis of Ticket #1330 (Central Message System)

## Statement / Rule
The current messaging system in Forgeron consists of two independent mechanisms:

### 1. Toasts (Session-based)
- **Trait**: `Forgeron\Core\Traits\AddsToast` → writes to `session('toasts')`
- **Extension**: `AddsModelToast` for CRUD operations
- **Feature-Entity**: `Forgeron\Entities\Feature\Toasts` (ucid: `toasts`, origin: `core`)
- **Settings**: `AdminToasts` (Core), `ToastShopActive` (Shop, App level)
- **Frontend**: `Toasts.vue` renders everything from the session

### 2. Hints (Array-based)
- **Creator**: `Order::adjustItems()` → `validateOrderItem()` → `Product::validateQuantity()`
- **Transport**: `Inertia::share('itemHints', ...)` and `Inertia::share('orderHints', ...)`
- **Frontend**: `Cart.vue` checks keys manually
- **Blocking**: Hardcoded in `ValidateOrder` Middleware (Key-Filtering)

### Locations of `addToast` usage
- `ValidateOrder.php` — 4× (Limit, Max, Min, Min Order Value)
- `CartController.php` — 1× (Error on adding)
- `OrderController.php` (Admin) — 2×
- `NewsBroadcastController.php` — 1×
- `ModelController.php` (Core) — 1×
- `AccessController.php` (Core) — 1×
- `StoreOne.php` / `UpdateOne.php` — 1× each
- `FrontendComponentController.php` (Dev-Tools) — 2×

### Key Comment
`ValidateOrder.php:57`:
> "this should not be needed if we had a service that decides where different types of hints should be displayed"

## Example
```php
// Toast (Session)
$this->addToast('', $message, 'error');

// Hint (Array)
$hints['max'] = trans('models.products.hints.ORDER_MAX');
```

## Tags
forgeron, php, messaging, toasts, hints, architecture
