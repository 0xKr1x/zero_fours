"""
ZeroFours - URL Encoding Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class EncodingBypass(BaseBypassModule):
    """URL encoding-based 403 bypass techniques"""
    
    @property
    def name(self) -> str:
        return "URL Encodings"
        
    @property
    def payload_key(self) -> str:
        return "encodings"
        
    async def test(self, encoding: str, client) -> Optional[dict]:
        """Test a single encoding bypass"""
        headers = {}
        
        # Add custom headers from config
        for h in self.config.custom_headers:
            if ': ' in h:
                k, v = h.split(': ', 1)
                headers[k] = v
        
        # Add User-Agent
        if self.config.user_agent:
            headers['User-Agent'] = self.config.user_agent
        
        # Clean target URL without trailing slash
        base_url = self.target.rstrip('/')
        
        # Build URL with encoding
        if '{path}' in encoding:
            encoded_path = encoding.format(path=self.path)
            url = f"{self.scheme}://{self.domain}/{encoded_path.lstrip('/')}"
        else:
            # Determine if it's suffix-like or prefix-like
            # Suffix-like payloads start with: ?, &, #, *, ; or . (but not ..)
            if encoding.startswith(('?', '&', '#', '*', ';')) or (encoding.startswith('.') and not encoding.startswith('..')):
                url = base_url + encoding
            else:
                # Prepend to the path
                prefix = encoding.lstrip('/')
                if self.path:
                    # Check if prefix ends with a slash-like character
                    ends_with_slash = prefix.endswith('/') or any(prefix.lower().endswith(s) for s in ('%2f', '%252f', '%c0%af', '%ef%bc%8f', '%25252f'))
                    if ends_with_slash or not prefix:
                        url = f"{self.scheme}://{self.domain}/{prefix}{self.path}"
                    else:
                        url = f"{self.scheme}://{self.domain}/{prefix}/{self.path}"
                else:
                    url = f"{self.scheme}://{self.domain}/{prefix}"
        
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
                'type': 'encoding',
                'technique': encoding,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': url
            }
        return None