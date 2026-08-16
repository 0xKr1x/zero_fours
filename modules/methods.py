"""
ZeroFours - HTTP Method Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class MethodBypass(BaseBypassModule):
    """HTTP method-based 403 bypass techniques"""
    
    @property
    def name(self) -> str:
        return "HTTP Methods"
        
    @property
    def payload_key(self) -> str:
        return "methods"
        
    async def test(self, method: str, client) -> Optional[dict]:
        """Test a single HTTP method bypass"""
        headers = {}
        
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
            method=method,
            headers=headers,
            timeout=self.config.timeout,
            retries=self.config.retries
        )
        
        if response:
            return {
                'type': 'method',
                'technique': method,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': self.target
            }
        return None