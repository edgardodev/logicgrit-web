"""Container entry points; private storage is never routed by the public proxy."""
import ipaddress
import os
from gateway import application, internal, serve

def public(env,start):
    # Caddy overwrites this header. Trust only its explicit IP on the edge network.
    trusted = os.environ.get('LG_TRUSTED_PROXY_IP', '')
    try:
        if not trusted or ipaddress.ip_address(env.get('REMOTE_ADDR','')) != ipaddress.ip_address(trusted):
            raise ValueError('untrusted peer')
        client = str(ipaddress.ip_address(env.get('HTTP_X_LG_CLIENT_IP','')))
    except ValueError:
        return serve(lambda _: (403, {'error':'origin'}),env,start)
    return application({**env,'REMOTE_ADDR':client},start)

def private(env,start):
    return internal(env,start)
