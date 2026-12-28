# Website address helpers.
import re
from urllib.parse import urlparse
def host(u):
    try: return re.sub(r'^www\.','',(urlparse(u).hostname or '').lower())
    except ValueError: return ''
# the registrable part of a host name: shop.example.co.uk -> example.co.uk
def reg(h):
    p=h.split('.')
    return '.'.join(p[-3:] if len(p)>2 and p[-2] in('co','com','org','net','ac','gov') and len(p[-1])==2 or len(p)>2 and p[-1]=='in' and p[-2] in('bank','fin','gen','ind','firm','edu','res','nic') else p[-2:])
