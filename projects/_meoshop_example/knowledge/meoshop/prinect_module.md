# Prinect Module Architecture

## Structure

The Prinect integration is split between a Vendor Package and the Main Application.

### Vendor Package (`vendor/meo/prinect`)
- **Namespace**: `Meo\Prinect\`
- **Core Logic**:
  - `Entities/`: Feature definitions (`Prinect.php`, `PrinectProductSync.php`)
  - `Models/`: Eloquent models (`PrinectProduct`, `PrinectCustomer`, `PrinectPriceScale`)
  - `Http/Controllers/`: Web endpoints
- **Key Files**:
  - `src/Entities/Feature/PrinectProductSync.php`: Handles product data synchronization logic.
  - `src/Models/PrinectPriceScale.php`: Handles price scale logic.

### Main Application (`app/`)
- **Console Commands**: The artisan commands that trigger synchronization are located here, NOT in the vendor package.
  - `app/Console/Commands/ImportPrinectCustomer.php` -> `prinect:customer:import`
  - `app/Console/Commands/ImportPrinectMedia.php` -> `prinect:media:import`

## Key Workflows

### Media Import (`prinect:media:import`)
- Defined in: `app/Console/Commands/ImportPrinectMedia.php`
- Logic:
  1. Iterates through all `PrinectCustomer`s of a portal.
  2. Scans `storage/app/prinect/media-updates/{customer}/` for files.
  3. Matches files to Products via `reference` (filename = reference).
  4. Updates `images` and `attachments` collections.
  5. Uses `sha1_file` to detect changes (Optimization pending: Hash Caching).

### Product Import (`prinect:customer:import`)
- Defined in: `app/Console/Commands/ImportPrinectCustomer.php`
- Logic: Uses `PrinectProductSync` feature entity from the vendor package.
