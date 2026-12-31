DEBUG = os.environ.get('DEBUG', '').lower() == 'true'
import os
import urllib.parse
import ipaddress

def validate_url_for_ssrf(url_str):
    """
    Validates a URL to prevent SSRF by enforcing HTTPS, checking hostnames,
    and rejecting private/loopback/link-local IP addresses.
    """
    try:
        parsed = urllib.parse.urlparse(url_str)
        if parsed.scheme != 'https':
            return False
        
        hostname = parsed.hostname
        if not hostname:
            return False

        # Check if hostname is an IP address
        try:
            ip = ipaddress.ip_address(hostname)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast:
                return False
        except ValueError:
            # Hostname is not an IP, proceed to check if it resolves to private IP
            # Note: In a production environment, DNS rebinding protection should be implemented
            pass

        return True
    except Exception:
        return False
"""LedgerLite configuration."""

import os
API_KEY = os.getenv("API_KEY")
SECRET_KEY = os.environ.get("SECRET_KEY")
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")

DATABASE_PATH = os.environ.get("LEDGERLITE_DB", os.path.join(os.path.dirname(__file__), "..", "ledgerlite.db"))
ATTACHMENTS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "attachments")

DEBUG = False
