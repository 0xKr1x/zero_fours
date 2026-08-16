"""
ZeroFours - Protocol Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class ProtocolBypass(BaseBypassModule):
    """Protocol-based 403 bypass techniques"""
    
    @property
    def name(self) -> str:
        return "Protocols"
        
    @property
    def payload_key(self) -> str:
        return "protocols"
        
    async def test(self, protocol: str, client) -> Optional[dict]:
        """Test a single protocol bypass"""
        headers = {}
        
        # Add custom headers from config
        for h in self.config.custom_headers:
            if ': ' in h:
                k, v = h.split(': ', 1)
                headers[k] = v
        
        # Add User-Agent
        if self.config.user_agent:
            headers['User-Agent'] = self.config.user_agent
        
        # Build URL with different protocol (path starts with / or is empty)
        # Note: self.parsed_url.path starts with / or is empty.
        path_str = self.parsed_url.path if self.parsed_url.path else "/"
        url = f"{protocol}://{self.domain}{path_str}"
        
        # Add delay if specified
        if self.config.delay > 0:
            await asyncio.sleep(self.config.delay / 1000.0)
        
        # Send request
        response = await safe_request_async(
            client=client,
            url=url,
            method="GET",
            headers=headers,
            timeout=self.config.timeout,
            retries=self.config.retries
        )
        
        if response:
            return {
                'type': 'protocol',
                'technique': protocol,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': url
            }
        return None