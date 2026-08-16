"""
ZeroFours - Path Manipulation Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class PathBypass(BaseBypassModule):
    """Path manipulation-based 403 bypass techniques (pre-path traversals)"""
    
    @property
    def name(self) -> str:
        return "URL Paths"
        
    @property
    def payload_key(self) -> str:
        return "paths"
        
    async def test(self, path_technique: str, client) -> Optional[dict]:
        """Test a single path manipulation bypass"""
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
        
        # Build URL with path manipulation
        if '{path}' in path_technique:
            modified_path = path_technique.format(path=self.path)
            url = f"{self.scheme}://{self.domain}/{modified_path.lstrip('/')}"
        else:
            # For paths payload, determine if it's suffix-like or prefix-like
            # Suffix-like payloads start with: ?, &, #, *, ; or . (but not ..)
            if path_technique.startswith(('?', '&', '#', '*', ';')) or (path_technique.startswith('.') and not path_technique.startswith('..')):
                url = base_url + path_technique
            else:
                # Prefix-like payload: prepend to the path
                prefix = path_technique.lstrip('/')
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
                'type': 'path',
                'technique': path_technique,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': url
            }
        return None


class EndpathBypass(BaseBypassModule):
    """Endpath suffix manipulation-based 403 bypass techniques"""
    
    @property
    def name(self) -> str:
        return "URL Endpaths"
        
    @property
    def payload_key(self) -> str:
        return "endpaths"
        
    async def test(self, endpath: str, client) -> Optional[dict]:
        """Test a single endpath bypass (appended directly)"""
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
        url = base_url + endpath
        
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
                'type': 'endpath',
                'technique': endpath,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': url
            }
        return None