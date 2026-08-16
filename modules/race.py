"""
ZeroFours - Race Condition Bypass Module
Made with ❤️ by github.com/0xkr1x
"""

import asyncio
from typing import Optional, List, Union
from colorama import Fore, Style
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class RaceConditionBypass(BaseBypassModule):
    """Race condition-based 403 bypass techniques"""
    
    @property
    def name(self) -> str:
        return "Race Condition"
        
    @property
    def payload_key(self) -> Optional[str]:
        # Runs once if --race option is enabled
        return None
        
    async def test(self, payload: str, client) -> Optional[List[dict]]:
        """Test race condition bypass with multiple concurrent requests"""
        if not self.config.race_condition:
            return None
            
        print(f"\n{Fore.MAGENTA}[+] Race Condition Test:{Style.RESET_ALL}")
        print(f"    Requests: {self.config.race_requests}")
        print(f"    Concurrency Limit (Semaphores): {self.config.race_threads}")
        
        headers = {}
        
        # Add custom headers from config
        for h in self.config.custom_headers:
            if ': ' in h:
                k, v = h.split(': ', 1)
                headers[k] = v
        
        # Add User-Agent
        if self.config.user_agent:
            headers['User-Agent'] = self.config.user_agent
            
        results = []
        lock = asyncio.Lock()
        sem = asyncio.Semaphore(self.config.race_threads)
        
        # Check if success was found
        success_found = False
        
        async def send_request(request_id):
            nonlocal success_found
            async with sem:
                response = await safe_request_async(
                    client=client,
                    url=self.target,
                    method="GET",
                    headers=headers,
                    timeout=self.config.timeout,
                    retries=self.config.retries
                )
                
                if response:
                    async with lock:
                        res = {
                            'type': 'race',
                            'technique': f'Race Condition (Request #{request_id})',
                            'status_code': response.status_code,
                            'content_length': len(response.content),
                            'url': self.target
                        }
                        results.append(res)
                        
                        # Check if this is a success
                        if 200 <= response.status_code < 300:
                            if not success_found:
                                success_found = True
                                print(f"{Fore.GREEN}[SUCCESS] Race condition bypass found!{Style.RESET_ALL}")
                                print(f"{Fore.WHITE}           Request #{request_id} returned {response.status_code}{Style.RESET_ALL}")
                            return True
                return False
                
        # Create all coroutines
        tasks = [send_request(i + 1) for i in range(self.config.race_requests)]
        
        # Run them concurrently
        await asyncio.gather(*tasks)
        
        # Print summary
        if not success_found:
            print(f"{Fore.YELLOW}[!] No race condition bypass found{Style.RESET_ALL}")
        else:
            print(f"{Fore.GREEN}[+] Race condition bypass confirmed!{Style.RESET_ALL}")
            
        # Count status codes
        status_counts = {}
        for r in results:
            code = r.get('status_code', 0)
            status_counts[code] = status_counts.get(code, 0) + 1
            
        print(f"{Fore.WHITE}    Status Code Distribution:{Style.RESET_ALL}")
        for code, count in sorted(status_counts.items()):
            color = Fore.GREEN if 200 <= code < 300 else Fore.RED
            print(f"    {color}{code}: {count}{Style.RESET_ALL}")
            
        return results