# Rule: PHP Code Standards

## PSR-12 Extended Coding Style

This project follows [PSR-12](https://www.php-fig.org/psr/psr-12/) as the base standard for PHP code.

## Laravel Conventions

### Naming Conventions
- **Controller**: Singular, `PascalCase`, suffix `Controller` (e.g., `UserController`)
- **Models**: Singular, `PascalCase` (e.g., `User`, `OrderItem`)
- **Migrations**: `snake_case`, descriptive (e.g., `create_users_table`, `add_status_to_orders`)
- **Routes**: `kebab-case`, plural for resources (e.g., `/api/users`, `/api/order-items`)
- **Variables**: `camelCase` (e.g., `$userName`, `$orderTotal`)
- **Methods**: `camelCase`, descriptive (e.g., `getUserById()`, `calculateTotal()`)

### Eloquent Models
- Use Eloquent relationships instead of manual joins where possible
- Explicitly define `$fillable` or `$guarded`
- Use Accessors/Mutators for data formatting

### Service Layer
- Place complex business logic in Service classes, not in Controllers
- Store services in `app/Services/`
- Use Dependency Injection

## Code Quality

### Comments
- **Language**: English (ALWAYS)
- **DocBlocks**: For all public/protected methods
- **Inline Comments**: Only if code is not self-explanatory

### Type Hints
- Use type hints for all parameters and return types
- Use `strict_types=1` in all new files

### Error Handling
- Use specific exceptions instead of generic `Exception`
- Log errors with meaningful context

## See also

- @javascript.md - JavaScript/Vue.js Standards
- @git.md - Git Commit Standards
- Project-specific code standards may exist in `projects/{name}/rules/code_standards/`
