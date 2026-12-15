# Infrastructure

Owns database connection/pool lifecycle, Redis/cache adapters, object storage, outbound messaging, and observability adapters. Business modules depend on interfaces here; infrastructure must not import API routers.
