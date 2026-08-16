"""
ZeroFours - Base Bypass Module Interface
Made with ❤️ by github.com/0xkr1x
"""

from abc import ABC, abstractmethod
from typing import Optional
from urllib.parse import urlparse
from modules.config import ScanConfig

class BaseBypassModule(ABC):
    """Abstract Base Class for all bypass modules"""
    
    def __init__(self, config: ScanConfig, target: str, parsed_url):
        self.config = config
        self.target = target
        self.parsed_url = parsed_url
        self.scheme = parsed_url.scheme
        self.domain = parsed_url.netloc
        # Clean path: remove leading slash
        self.path = parsed_url.path.lstrip('/')
        
    @property
    @abstractmethod
    def name(self) -> str:
        """The display name of this module"""
        pass
        
    @property
    @abstractmethod
    def payload_key(self) -> str:
        """The payloads dict key associated with this module (e.g. 'headers')"""
        pass
        
    @abstractmethod
    async def test(self, payload: str, client) -> Optional[dict]:
        """Run bypass test asynchronously"""
        pass
