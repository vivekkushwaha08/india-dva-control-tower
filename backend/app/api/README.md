# API layer

Existing FastAPI routes are preserved in `app/main.py` during this migration. Split new endpoints into versioned routers here (manufacturer, supplier and auditor). Keep HTTP concerns in this layer; domain logic belongs in modules or dva_engine.
