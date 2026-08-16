"""
ZeroFours - Header Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class HeaderBypass(BaseBypassModule):
    """Header-based 403 bypass techniques"""
    
    @property
    def name(self) -> str:
        return "HTTP Headers"
        
    @property
    def payload_key(self) -> str:
        return "headers"
        
    async def test(self, header_line: str, client) -> Optional[dict]:
        """Test a single header bypass technique"""
        headers = {}
        
        # Parse header: "Header-Name: Value"
        if ': ' in header_line:
            key, value = header_line.split(': ', 1)
            # Replace placeholders
            try:
                value = value.format(
                    path=self.path, 
                    domain=self.domain, 
                    url=self.target
                )
            except (KeyError, ValueError, IndexError):
                pass
            headers[key] = value
        
        # Add custom headers from config
        for h in self.config.custom_headers:
            if ': ' in h:
                k, v = h.split(': ', 1)
                headers[k] = v
        
        # Add User-Agent
        if self.config.user_agent:
            headers['User-Agent'] = self.config.user_agent
        
        # Add delay if specified
        if self.config.delay > 0:
            await asyncio.sleep(self.config.delay / 1000.0)
        
        # Send request
        response = await safe_request_async(
            client=client,
            url=self.target,
            method="GET",
            headers=headers,
            timeout=self.config.timeout,
            retries=self.config.retries
        )
        
        if response:
            return {
                'type': 'header',
                'technique': header_line,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': self.target
            }
        return None