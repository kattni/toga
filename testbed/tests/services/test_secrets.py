async def test_secrets(app):
    """A secret can be stored, read, replaced and deleted."""
    key = "testbed-secret"
    # Clear anything a previous run left behind.
    await app.secrets.delete(key)
    try:
        assert await app.secrets.get(key) is None

        await app.secrets.set(key, "first ✓")
        assert await app.secrets.get(key) == "first ✓"

        # The largest value Toga allows can be stored on every platform.
        await app.secrets.set(key, "x" * 1280)
        assert await app.secrets.get(key) == "x" * 1280

        await app.secrets.delete(key)
        assert await app.secrets.get(key) is None
    finally:
        await app.secrets.delete(key)
