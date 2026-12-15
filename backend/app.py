"""Canonical ASGI entry point for LipaRahisi.

This transitional adapter keeps existing application behavior intact while
business capabilities are extracted from backend.main into bounded modules.
New deployment commands should target ``backend.app:app``.
"""
from backend.main import app

__all__ = ["app"]
