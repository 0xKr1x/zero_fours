"""
ZeroFours - Port Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class PortBypass(BaseBypassModule):
    """Port-based 403 bypass techniques"""
    
    @property
    def name(self) -> str:
        return "Ports"
        
    @property
    def payload_key(self) -> str:
        return "ports"
        
    async def test(self, port: str, client) -> Optional[dict]:
        """Test a single port bypass"""
        headers = {}
        
        # Add custom headers from config
        for h in self.config.custom_headers:
            if ': ' in h:
                k, v = h.split(': ', 1)
                headers[k] = v
        
        # Add User-Agent
        if self.config.user_agent:
            headers['User-Agent'] = self.config.user_agent
        
        # Build URL with different port
        clean_host = self.domain.split(':')[0]
        path_str = self.parsed_url.path if self.parsed_url.path else "/"
        url = f"{self.scheme}://{clean_host}:{port}{path_str}"
        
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
                'type': 'port',
                'technique': port,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': url
            }
        return None