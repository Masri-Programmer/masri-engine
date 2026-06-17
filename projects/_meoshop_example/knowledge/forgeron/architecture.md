# Forgeron Architecture (Summary)

The Forgeron framework is based on a metadata-driven 3-level system that separates database definitions, UI configurations, and context-specific schemas.

## The Chain of Responsibility (Inheritance)
Resources inherit along this chain, allowing extensibility while maintaining the stability of the vendor packages:

1.  **Vendor Definition** (`vendor/.../Definitions/`): Database structure & default relationships of the package.
2.  **App Definition** (`app/Forgeron/Definitions/`): App-specific DB adjustments.
3.  **App Configuration** (`app/Forgeron/Configurations/`): **UI Logic**, attributes (e.g., `TextString`, `ModelSelect`), validation, and layouts. *This is where most of the work happens.*
4.  **Resource Schema** (`app/Forgeron/ResourceSchemas/{Area}/`): Context-specific overrides (e.g., permissions/visibility for Admin vs. Shop).

## Best Practices
- **DB Changes**: Put in the `Definition`.
- **UI Adjustments (Labels, Types)**: Put in the `Configuration`.
- **Permissions & Filters**: Put in the `Schema`.

---
*Reference: `vendor/forgeron/forgeron/resources/docs/en/dev/backend/Architecture.md`*
