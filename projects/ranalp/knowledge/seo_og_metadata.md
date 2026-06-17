---
title: SEO & Open Graph Metadata System
tags: [seo, open-graph, i18n, backend, frontend, share]
---

# 🌐 SEO & Open Graph Metadata System

This document outlines the architecture, implementation, and integration of the SEO and Open Graph (OG) system across the Laravel + Inertia.js + Vue 3 stack.

---

## 🏗️ Architecture Overview

For modern Single Page Applications (SPAs), search engine bots (like Googlebot) and social media crawlers (like Facebook's `og-crawler`, LinkedIn's `PostInspector`, and WhatsApp's preview generators) request the page via simple HTTP GET requests. Because most crawlers do not execute JavaScript/Vue.js, relying entirely on client-side routing or client-side meta tags (like Inertia's `<Head>`) results in crawlers seeing missing or untranslated placeholders.

To achieve maximum SEO compliance and rich preview cards, this project implements a hybrid **Server-Side Meta Injection** + **Dynamic Translation Loader** system.

```mermaid
graph TD
    A[Social/Search Crawler] -->|GET Request| B(Laravel Router / Controller)
    B -->|Fetch PageMeta / Models| C{Metadata Resolved?}
    C -->|Yes| D[Load & Flatten Locale JSON Files]
    D -->|Inject Translations| E[app.blade.php Template]
    E -->|Render Server Raw HTML| F[Rich Metadata Preview Generated]
```

---

## ⚙️ Server-Side Meta Injection

All routes and controllers that output raw HTML have been updated to utilize Laravel's `withViewData()` method. This passes PHP variables directly into the root Blade layout template (`app.blade.php`), bypassing the JavaScript execution requirement.

### 1. Root Layout: `app.blade.php`
The Blade layout parses these variables and injects them as default fallback structures:
```html
{{-- SEO Meta Tags --}}
<meta name="description" content="{{ $og_description ?? __('meta.description') }}">

{{-- Open Graph / Facebook --}}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{{ config('app.name', 'Masri Programmer') }}">
<meta property="og:title" content="{{ $og_title ?? config('app.name', 'Masri Programmer') }}">
<meta property="og:description" content="{{ $og_description ?? __('meta.description') }}">
<meta property="og:url" content="{{ $og_url ?? url()->current() }}">
<meta property="og:image" content="{{ $og_image ?? asset('512x512_logo_dark_bg.png') }}">
```

### 2. Standard Closure Routes (`routes/web.php`)
Static pages utilize closures to fetch dynamic metadata from local localization files:
```php
Route::get('privacy-policy', fn () => Inertia::render('PrivacyPolicy')
    ->withViewData([
        'og_title' => __('privacyPolicy.title'),
        'og_description' => Str::limit(strip_tags(__('privacyPolicy.meta_description')), 160),
        'og_url' => route('privacy-policy'),
    ])
)->name('privacy-policy');
```

---

## 🔄 Dynamic Backend Translation Loader

> [!important]
> Localization JSON files reside in `resources/js/locales/*.json` (e.g. `de.json`, `en.json`) for `vue-i18n`. Laravel's native backend `__('key')` helper normally cannot access these files.

To avoid duplicate translation files, `AppServiceProvider` dynamically imports, flattens, and registers all frontend JSON strings into Laravel's backend translator at runtime.

### Reflection-Based Injection (`AppServiceProvider.php`)
```php
protected function loadJsonTranslations(): void
{
    $localesPath = resource_path('js/locales');
    if (! is_dir($localesPath)) {
        return;
    }

    $translator = app('translator');
    $reflection = new \ReflectionClass($translator);
    $property = $reflection->getProperty('loaded');
    $property->setAccessible(true);
    $loaded = $property->getValue($translator);

    $files = glob("{$localesPath}/*.json");
    foreach ($files as $file) {
        $filename = basename($file);
        if (str_contains($filename, '-pricing')) {
            continue;
        }

        $locale = pathinfo($filename, PATHINFO_FILENAME);
        $translations = [];

        // 1. Read main JSON (e.g., de.json)
        $data = json_decode(file_get_contents($file), true);
        if (is_array($data)) {
            $translations = \Illuminate\Support\Arr::dot($data);
        }

        // 2. Read pricing components (e.g., de-pricing.json)
        $pricingFile = "{$localesPath}/{$locale}-pricing.json";
        if (file_exists($pricingFile)) {
            $pricingData = json_decode(file_get_contents($pricingFile), true);
            if (is_array($pricingData)) {
                $translations = array_merge($translations, \Illuminate\Support\Arr::dot($pricingData));
            }
        }

        // 3. Inject keys into Translator memory
        if (! empty($translations)) {
            foreach ($translations as $key => $value) {
                // Populate flat JSON store
                $loaded['*']['*'][$locale][$key] = $value;

                // Populate dotted group stores
                if (str_contains($key, '.')) {
                    [$group, $item] = explode('.', $key, 2);
                    $loaded['*'][$group][$locale][$item] = $value;
                }
            }
        }
    }

    $property->setValue($translator, $loaded);
}
```

---

## 🎨 Client-Side Share Integration

The custom share component provides an interactive interface for users to share urls to popular platforms.

```mermaid
graph LR
    A[Layout.vue] -->|Props: head, description| B[ScrollTop.vue]
    B -->|Prop: page-title| C[ShareAction.vue]
    C -->|Calculates resolvedShareUrl| D[Social Media API Intent / Clipboard Copy]
```

### 1. Unified Share Button (`ShareAction.vue`)
An interactive, responsive component nested inside the floating action buttons (`ScrollTop.vue`).
* **Facebook**: `https://www.facebook.com/sharer/sharer.php?u={url}`
* **X (Twitter)**: `https://x.com/intent/tweet?url={url}&text={text}`
* **LinkedIn**: `https://www.linkedin.com/sharing/share-offsite/?url={url}`
* **WhatsApp**: `https://wa.me/?text={text}%20{url}`
* **Instagram**: Copies the resolved link to the user's clipboard and redirects them to the Instagram page with a toast notice (since Instagram has no direct sharing API).
* **Email**: Opens default mail client via `mailto:?subject={title}&body={text}+{url}`.

### 2. Props Flow
* [Layout.vue](file:///c:/Users/super/Desktop/obsidian/masri-programmer-app/resources/js/layouts/Layout.vue):
  `<ScrollTop :head="head" :description="description" />`
* [ScrollTop.vue](file:///c:/Users/super/Desktop/obsidian/masri-programmer-app/resources/js/components/ScrollTop.vue):
  `<ShareAction :page-title="head" />`

---

## 🏷️ SEO Translation Keys Reference

| Route / Page | SEO Title Key | SEO Description Key |
| :--- | :--- | :--- |
| **Homepage** | `homepage.meta_title` | `homepage.meta_description` |
| **Pricing** | `pricing.title` | `pricing.meta_description` |
| **Cost Wizard** | `pricing.estimatorTitle` | `pricing.estimatorDescription` |
| **Automation** | `automation.meta_title` | `automation.meta_description` |
| **FAQ** | `faq.title` | `faq.meta_description` |
| **Imprint** | `imprint.title` | `imprint.meta_description` |
| **Privacy Policy** | `privacyPolicy.title` | `privacyPolicy.meta_description` |
| **Terms & Conditions** | `termsConditions.title` | `termsConditions.meta_description` |
| **Contact** | `contactForm.title` | `contactForm.meta_description` |

---

## 🧪 Verification & Debugging

When deploying updates or adding new pages, verify SEO meta rendering using the following steps:

1. **Verify Raw HTML**: Open a browser tab to the page, click **View Page Source** (Ctrl+U), and verify that all `<meta property="og:*">` tags contain the expected values and NOT raw template variables.
2. **Run Backend Tests**:
   ```bash
   php artisan test --compact --filter=OpenGraph
   ```
3. **Flush Crawler Cache**:
   * For Facebook/WhatsApp: Enter the URL in the **[Facebook Debugger](https://developers.facebook.com/tools/debug/)** and click **Scrape Again**.
   * For LinkedIn: Enter the URL in the **[LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/)** to refresh their indexed snapshot.
