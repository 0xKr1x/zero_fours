"""
ZeroFours - Wayback Machine Checker
Made with ❤️ by github.com/0xkr1x
"""

import json
from typing import Optional
from urllib.parse import quote
from colorama import Fore, Style
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class WaybackChecker(BaseBypassModule):
    """Wayback Machine integration for finding historical snapshots"""
    
    @property
    def name(self) -> str:
        return "Wayback Machine"
        
    @property
    def payload_key(self) -> Optional[str]:
        # None means this plugin does not require loading a payload file
        return None
        
    async def test(self, payload: str, client) -> Optional[dict]:
        """Check Wayback Machine for archived snapshots"""
        if self.config.verbose:
            print(f"\n{Fore.MAGENTA}[+] Checking Wayback Machine...{Style.RESET_ALL}")
            
        encoded_target = quote(self.target, safe='')
        url = f"https://archive.org/wayback/available?url={encoded_target}"
        headers = {'User-Agent': 'ZeroFours/2.0'}
        
        response = await safe_request_async(
            client=client,
            url=url,
            method="GET",
            headers=headers,
            timeout=self.config.timeout,
            retries=2
        )
        
        if response and response.status_code == 200:
            try:
                data = response.json()
                snapshot = data.get('archived_snapshots', {}).get('closest', {})
                
                if snapshot.get('available'):
                    # Print snapshot info if in verbose mode or as a scan discovery
                    print(f"{Fore.GREEN}[SUCCESS] Wayback: Archived snapshot found!{Style.RESET_ALL}")
                    print(f"{Fore.WHITE}           URL: {snapshot.get('url', 'N/A')}{Style.RESET_ALL}")
                    print(f"{Fore.WHITE}           Timestamp: {snapshot.get('timestamp', 'N/A')}{Style.RESET_ALL}")
                    return {
                        'type': 'wayback',
                        'technique': 'Wayback Archive Lookup',
                        'status_code': 200,
                        'url': snapshot.get('url', 'N/A'),
                        'timestamp': snapshot.get('timestamp', 'N/A')
                    }
                else:
                    if self.config.verbose:
                        print(f"{Fore.YELLOW}[!] No archived snapshots found{Style.RESET_ALL}")
            except Exception:
                if self.config.verbose:
                    print(f"{Fore.RED}[!] Invalid response from Wayback Machine{Style.RESET_ALL}")
        else:
            if self.config.verbose:
                print(f"{Fore.RED}[!] Wayback Machine request failed{Style.RESET_ALL}")
                
        return None