"""
ZeroFours - SQLi/WAF Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class SQLiBypass(BaseBypassModule):
    """SQL injection and WAF bypass techniques"""
    
    @property
    def name(self) -> str:
        return "SQLi/WAF Bypasses"
        
    @property
    def payload_key(self) -> str:
        return "sqli"
        
    async def test(self, sqli_payload: str, client) -> Optional[dict]:
        """Test a single SQL injection bypass"""
        headers = {}
        
        # Add custom headers from config
        for h in self.config.custom_headers:
            if ': ' in h:
                k, v = h.split(': ', 1)
                headers[k] = v
        
        # Add User-Agent
        if self.config.user_agent:
            headers['User-Agent'] = self.config.user_agent
        
        # Build URL with SQLi payload
        clean_target = self.target.rstrip('/')
        url = f"{clean_target}/{sqli_payload}"
        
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
                'type': 'sqli',
                'technique': sqli_payload,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': url
            }
        return None