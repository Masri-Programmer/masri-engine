# Forgeron Core Knowledge Base

This file contains the consolidated core knowledge about the Forgeron framework.

## 1. The Core Philosophy
- **Metadata-Driven**: The backend defines the structure, logic, and behavior; the frontend renders it dynamically.
- **No Code Duplication**: Standardized systems for forms, actions, and display.
- **Structure-Hierarchy**: Components are resolved through a hierarchy with fallbacks:
  `Structure (e.g. Shop) -> Base Structure (e.g. Admin) -> Forgeron (Core)`.

## 2. Resource System
The central pillar of Forgeron, shared by Display, Form, and Action systems.
- **Backend Responsibility**: Delivers `meta.config.forms` and `meta.config.actions`.
- **Frontend Responsibility**: Uses these meta-configs to load and render Vue components dynamically.
- **`areaRoute`**: Abstracted routing function that handles specific areas (admin, shop, etc.) automatically.

## 3. Entities
Specialized classes for specific model instances or custom logic.
- **Key identification**: Linked via a `key` column.
- **Model Integration**: Use `HasEntityClasses` trait and implement `ModelEntityContract`.
- **Flexibility**: Allows different behaviors for instances of the same model without database bloat.

## 4. Module System (Levels)
| Level | Name | Examples | Dependencies |
| :--- | :--- | :--- | :--- |
| **0** | **Core** | Forgeron | None |
| **1** | **Support** | Portals, Teams, Media, Workflows | Level 0 |
| **2** | **Building**| Shop, Invoices | Level 0, 1 |
| **3** | **Features**| Print Shop, Web2Print, Logistics | Any |

## 6. Backend Architecture & Chain of Responsibility
Forgeron uses a 4-level inheritance chain to separate concerns:
1.  **Vendor Definition**: Basic DB structure & relations from the vendor package.
2.  **App Definition**: App-specific DB structure overrides.
3.  **App Configuration**: UI-Logic, attribute schemas, validation rules, and layout.
4.  **Schema (Context)**: Context-specific overrides for different Areas (Admin, Shop, etc.).

**Rule of Thumb:**
- **DB Changes** -> `Definition`
- **UI Logic (Labels, Types)** -> `Configuration`
- **Permissions & Context Filters** -> `Schema`

## 7. Core Traits (The Heart of Resources)
Traits located in `vendor/forgeron/forgeron/src/Core/ResourceSchemas/Traits/`:
- `HasAttributes`: Merges DB fields with UI configurations.
- `HasRelations`: Manages and maps Eloquent relations for the frontend.
- `HasRules`: Generates Laravel validation rules dynamically.
- `ProvidesAdjustments`: Modifies queries and defines list filters.
