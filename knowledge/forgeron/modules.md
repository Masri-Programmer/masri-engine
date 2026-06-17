# Forgeron Modules & Features

Forgeron uses a hierarchical module system (Levels 0-3) to organize functionalities and dependencies.

## Module Levels
- **Level 0 (Core)**: `Forgeron` core framework.
- **Level 1 (Support)**: Basic functions without high dependencies (Portals, Teams, Media, Workflows).
- **Level 2 (Building)**: Domain modules (Shop, Invoices). Depends on Level 0 & 1.
- **Level 3 (Features/Plugins)**: Specific extensions (Print Shop, Web2Print). No constraints on dependencies.

## Characteristics
- Modules inherit from `ModuleEntity`.
- Registration is done via `ProvidesPackage` trait in the Service Provider.
- **Features**: Groups of settings (`Settings`) that control the behavior of modules in a fine-grained manner.

---
*Reference: `vendor/forgeron/forgeron/resources/docs/en/dev/concepts/Modules.md`*
