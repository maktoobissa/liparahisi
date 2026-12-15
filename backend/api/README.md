# API

Owns FastAPI application composition, middleware, exception handlers, and router registration. Routers validate transport input and call application services; they must not contain SQL or provider-specific payment logic.
