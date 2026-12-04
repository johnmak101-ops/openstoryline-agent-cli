_LOCAL_CONNECT_HOSTS = frozenset({"127.0.0.1", "localhost", "::1", "0.0.0.0"})


def should_inline_media_as_base64(server_cfg=None) -> bool:
    if server_cfg is None:
        return False
    try:
        mcp = getattr(server_cfg, "local_mcp_server", None)
        if mcp is None:
            return False
        mode = getattr(mcp, "inline_media", "auto")
        if mode == "always":
            return True
        if mode == "never":
            return False
        host = (getattr(mcp, "connect_host", None) or "").strip().lower()
        if not host:
            return False
        return host not in _LOCAL_CONNECT_HOSTS
    except Exception:
        return False
