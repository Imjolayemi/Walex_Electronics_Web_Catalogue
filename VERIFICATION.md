# Verification — redesigned edition

## Passed

- All 21 original Django tests passed on the redesigned project. Coverage includes public routes, staff authorisation, CSRF, draft/media privacy, previews, product create/edit/publish/archive/delete, validated image upload/order/removal, SKU/price validation, stale-edit detection, output escaping, catalogue filters/search/sort/pagination, WhatsApp message encoding, categories, login/logout/rate limiting, availability and idempotent demo data.
- Fresh SQLite migrations and demo seeding succeeded. Database models and migrations remain identical to the supplied version.
- Browser layout inspection: nine page types at widths 360, 540, 768, 900, 1024 and 1440 in both light and dark themes: 108 page/width/theme combinations with no document horizontal overflow. Also checked 640x360, 1024x768 and 1440x900 in both themes: 54 further combinations, no horizontal overflow.
- Visual review of desktop home in both themes, catalogue, dark product details and dashboard, and mobile home/editor. Product images loaded. Mobile menu opened with Enter and closed with Escape.
- Browser theme switching, persistence after reload, shared preference across public/admin pages and System selection verified. Synchronous external theme bootstrap runs before CSS and respects the original Content Security Policy.

## Scope and limitations

- Runtime: Python 3.12.14 and Django 5.2.19. Python 3.14 is the compatibility target; actual execution on Windows/Python 3.14 and batch-script execution need verification on the user's computer. requirements.txt retains the supplied compatible dependency ranges.
- Browser tests used Django-rendered snapshots for visual/JavaScript QA; actual backend behaviour was tested through Django's test client. This is not a full live-browser end-to-end test, formal security audit or accessibility certification. Device OS theme changes were handled in code but not tested on physical devices.
- No production hosting, TLS configuration or real WhatsApp message delivery was performed. Contact details remain configurable placeholders. All demonstration imagery and prices are explicitly labelled.
- Windows setup now asks whether to add demo products. It never supplies a default admin password. An existing superuser is retained without prompting to create another.
