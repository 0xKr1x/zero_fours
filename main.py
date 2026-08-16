#!/usr/bin/env python3
"""
ZeroFours - 403/401 Bypass Tool
Main Entry Point (Asynchronous Plugin-Based Refactor)
Made with ❤️ by github.com/0xkr1x
Version: 2.0.0
"""

import argparse
import sys
import os
import json
import time
import asyncio
import importlib
import inspect
import random
import httpx
from urllib.parse import urlparse
from colorama import init, Fore, Style, Back

# Initialize colorama
init(autoreset=True)

# Import base configurations & utils
from modules.config import ScanConfig
from modules.base import BaseBypassModule
from modules.utils import (
    print_banner,
    color_status,
    load_payloads,
    load_proxies,
    load_urls,
    save_results
)

def load_plugins():
    """Dynamically load all bypass plugins from the modules directory"""
    plugins = []
    modules_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modules')
    
    # Add modules directory to sys.path to ensure dynamic imports work
    if modules_dir not in sys.path:
        sys.path.insert(0, modules_dir)
        
    for file in os.listdir(modules_dir):
        if file.endswith('.py') and file not in ('__init__.py', 'base.py', 'config.py', 'utils.py'):
            module_name = f"modules.{file[:-3]}"
            try:
                module = importlib.import_module(module_name)
                # Find all classes that inherit from BaseBypassModule
                for name, obj in inspect.getmembers(module):
                    if (inspect.isclass(obj) and 
                        issubclass(obj, BaseBypassModule) and 
                        obj is not BaseBypassModule):
                        plugins.append(obj)
            except Exception as e:
                print(f"{Fore.RED}[!] Error loading module {module_name}: {e}{Style.RESET_ALL}")
    return plugins

class ZeroFours:
    """Main tool class - orchestrates dynamic modules and asynchronous execution"""
    
    def __init__(self, config: ScanConfig):
        self.config = config
        self.results = []
        self.loaded_plugins = load_plugins()
        self.clients = {}
        
        # Dynamically load all payloads from payloads directory
        self.payloads = {}
        payloads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'payloads')
        if os.path.exists(payloads_dir):
            for file in os.listdir(payloads_dir):
                if file.endswith('.txt'):
                    key = file[:-4]
                    self.payloads[key] = load_payloads(os.path.join(payloads_dir, file))
        
        if self.config.verbose:
            print(f"{Fore.CYAN}[*] Loaded {len(self.loaded_plugins)} dynamic bypass plugins.{Style.RESET_ALL}")
            
    def prepare_target(self, target):
        """Prepare target URL for testing"""
        if not target.startswith(('http://', 'https://')):
            target = 'https://' + target
        return target
        
    def get_client(self) -> httpx.AsyncClient:
        """Get a pre-configured AsyncClient (rotating proxies if available)"""
        if not self.config.proxies:
            return self.clients[None]
        proxy = random.choice(self.config.proxies)
        return self.clients[proxy]

    async def run_single_async(self, target):
        """Run all test modules against a single target asynchronously"""
        target = self.prepare_target(target)
        parsed = urlparse(target)
        
        print(f"\n{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Target: {target}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
        
        # Instantiate plugins for this target
        plugins = [plugin_cls(self.config, target, parsed) for plugin_cls in self.loaded_plugins]
        
        # Calculate statistics
        total_tests = 0
        for plugin in plugins:
            if plugin.payload_key:
                payloads = self.payloads.get(plugin.payload_key, [])
                total_tests += len(payloads)
            else:
                # Dynamic plugins without payload files run once (e.g. Wayback, Race)
                if plugin.name == "Wayback Machine" and not self.config.wayback:
                    continue
                if plugin.name == "Race Condition" and not self.config.race_condition:
                    continue
                total_tests += 1
                
        print(f"{Fore.MAGENTA}[+] Total techniques loaded: {total_tests}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}[+] Concurrency Limit (Threads): {self.config.threads}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}[+] Delay: {self.config.delay}ms{Style.RESET_ALL}")
        if self.config.proxies:
            print(f"{Fore.MAGENTA}[+] Proxies loaded: {len(self.config.proxies)}{Style.RESET_ALL}")
        print()

        # Initialize httpx Clients
        # verify=False is global to bypass standard certificate check issues during WAF testing
        self.clients[None] = httpx.AsyncClient(verify=False, timeout=self.config.timeout)
        for p in self.config.proxies:
            self.clients[p] = httpx.AsyncClient(verify=False, proxy=p, timeout=self.config.timeout)

        # Build list of coroutines to execute
        tasks = []
        results = []
        
        for plugin in plugins:
            client = self.get_client()
            if plugin.payload_key:
                payloads = self.payloads.get(plugin.payload_key, [])
                for payload in payloads:
                    tasks.append((plugin.test(payload, client), plugin, payload))
            else:
                # Module runs once
                if plugin.name == "Wayback Machine" and not self.config.wayback:
                    continue
                if plugin.name == "Race Condition" and not self.config.race_condition:
                    continue
                tasks.append((plugin.test(None, client), plugin, None))
                
        if not tasks:
            print(f"{Fore.YELLOW}[!] No tasks configured to run for this target.{Style.RESET_ALL}")
            # Clean up clients
            for client in self.clients.values():
                await client.aclose()
            return []
            
        print(f"{Fore.MAGENTA}[+] Running {len(tasks)} tasks concurrently...{Style.RESET_ALL}\n")
        
        # Concurrency semaphore
        sem = asyncio.Semaphore(self.config.threads)
        
        async def worker(task_coro, plugin, payload):
            async with sem:
                try:
                    res = await task_coro
                    if res:
                        if isinstance(res, list):
                            for r in res:
                                if r:
                                    results.append(r)
                                    self.display_result(r)
                        else:
                            results.append(res)
                            self.display_result(res)
                except Exception as e:
                    if self.config.verbose:
                        print(f"{Fore.RED}[!] Error in module '{plugin.name}' (Payload: {payload}): {e}{Style.RESET_ALL}")

        # Execute all tasks concurrently
        await asyncio.gather(*(worker(coro, plugin, payload) for coro, plugin, payload in tasks))
        
        # Clean up HTTP sessions
        for client in self.clients.values():
            await client.aclose()
            
        self.results = results
        return results

    def display_result(self, result):
        """Display a single result with color"""
        if not result:
            return
            
        status = result.get('status_code', 0)
        color = color_status(status)
        
        test_type = result.get('type', 'unknown')
        technique = result.get('technique', '')
        content_len = result.get('content_length', 'N/A')
        
        # Truncate long techniques
        if len(technique) > 60:
            technique = technique[:57] + '...'
            
        if 200 <= status < 300:
            print(f"{color}[SUCCESS] {status} {Style.RESET_ALL}{Fore.WHITE}{technique}{Style.RESET_ALL}")
            print(f"{Fore.WHITE}           Content-Length: {content_len}{Style.RESET_ALL}")
            if result.get('url'):
                print(f"{Fore.WHITE}           URL: {result['url']}{Style.RESET_ALL}")
        elif 300 <= status < 400:
            if self.config.verbose:
                print(f"{color}[REDIRECT] {status} {Style.RESET_ALL}{Fore.WHITE}{technique}{Style.RESET_ALL}")
        elif 400 <= status < 500:
            if self.config.verbose:
                print(f"{color}[FORBIDDEN] {status} {Style.RESET_ALL}{Fore.WHITE}{technique}{Style.RESET_ALL}")
        elif 500 <= status < 600:
            if self.config.verbose:
                print(f"{color}[SERVER] {status} {Style.RESET_ALL}{Fore.WHITE}{technique}{Style.RESET_ALL}")

    async def run_async(self, urls):
        """Asynchronously scan multiple target URLs"""
        all_results = {}
        
        for url in urls:
            results = await self.run_single_async(url)
            all_results[url] = results
            
        # Summary
        print(f"\n{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Scan Summary{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
        
        for url, results in all_results.items():
            successful = [r for r in results if r and 200 <= r.get('status_code', 0) < 300]
            redirects = [r for r in results if r and 300 <= r.get('status_code', 0) < 400]
            errors = [r for r in results if r and 400 <= r.get('status_code', 0) < 500]
            server_errors = [r for r in results if r and 500 <= r.get('status_code', 0) < 600]
            
            print(f"\n{Fore.WHITE}URL: {url}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}    Successful (2xx): {len(successful)}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}    Redirects (3xx): {len(redirects)}{Style.RESET_ALL}")
            print(f"{Fore.RED}    Errors (4xx): {len(errors)}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}    Server Errors (5xx): {len(server_errors)}{Style.RESET_ALL}")
            
        # Save results
        if self.config.output:
            save_results(self.config.output, all_results)
            
        return all_results

    def run(self, urls):
        """Synchronous wrapper to run async scan loop"""
        return asyncio.run(self.run_async(urls))

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="ZeroFours - 403/401 Bypass Tool (Async Refactored)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py -u https://example.com/admin
  python main.py -u https://example.com/admin -t 20 -d 100
  python main.py -u https://example.com/admin -p proxies.txt -w
  python main.py -u https://example.com/admin -H "X-Custom: test" -v
  python main.py -l urls.txt -o results.json
  python main.py -u https://example.com/admin --race
        """
    )
    
    # Target options
    target_group = parser.add_mutually_exclusive_group(required=True)
    target_group.add_argument('-u', '--url', help='Target URL')
    target_group.add_argument('-l', '--list', help='File with list of URLs')
    
    # Scanning options
    parser.add_argument('-p', '--proxy', help='Proxy file path')
    parser.add_argument('-t', '--threads', type=int, default=10, 
                        help='Number of threads/concurrent requests (default: 10)')
    parser.add_argument('-d', '--delay', type=int, default=0, 
                        help='Delay in milliseconds (default: 0)')
    parser.add_argument('-v', '--verbose', action='store_true', 
                        help='Verbose mode')
    parser.add_argument('-w', '--wayback', action='store_true', 
                        help='Check Wayback Machine')
    parser.add_argument('-H', '--header', action='append', 
                        help='Custom header (can be used multiple times)')
    parser.add_argument('-a', '--useragent', 
                        help='Custom User-Agent')
    parser.add_argument('-o', '--output', 
                        help='Output file (JSON format)')
    parser.add_argument('--timeout', type=int, default=10, 
                        help='Request timeout in seconds (default: 10)')
    parser.add_argument('--retries', type=int, default=2, 
                        help='Number of retries (default: 2)')
    parser.add_argument('--no-color', action='store_true', 
                        help='Disable colored output')
    
    # Race condition options
    parser.add_argument('--race', action='store_true', 
                        help='Enable race condition bypass')
    parser.add_argument('--race-requests', type=int, default=300, 
                        help='Number of race requests (default: 300)')
    parser.add_argument('--race-threads', type=int, default=6, 
                        help='Race condition threads (default: 6)')
    
    args = parser.parse_args()
    
    # Disable colors if requested
    if args.no_color:
        Fore.GREEN = Fore.RED = Fore.YELLOW = Fore.CYAN = Fore.MAGENTA = Fore.WHITE = ''
        Style.RESET_ALL = Back.RESET = ''
        
    # Print banner
    print_banner()
    
    # Load URLs
    urls = []
    if args.url:
        urls.append(args.url)
    elif args.list:
        urls = load_urls(args.list)
        if not urls:
            print(f"{Fore.RED}[!] No URLs loaded from {args.list}{Style.RESET_ALL}")
            sys.exit(1)
            
    # Load proxies if provided
    proxies = []
    if args.proxy:
        proxies = load_proxies(args.proxy)
        if not proxies:
            print(f"{Fore.YELLOW}[!] Proxy file provided but no proxies loaded.{Style.RESET_ALL}")
            
    # Initialize config
    config = ScanConfig(
        threads=args.threads,
        delay=args.delay,
        verbose=args.verbose,
        wayback=args.wayback,
        custom_headers=args.header or [],
        user_agent=args.useragent or "Mozilla/5.0 (compatible; ZeroFours/2.0)",
        timeout=args.timeout,
        retries=args.retries,
        no_color=args.no_color,
        output=args.output,
        race_condition=args.race,
        race_requests=args.race_requests,
        race_threads=args.race_threads,
        proxies=proxies
    )
    
    # Initialize tool
    tool = ZeroFours(config)
    
    # Run tool
    try:
        results = tool.run(urls)
        print(f"\n{Fore.GREEN}[+] All scans completed!{Style.RESET_ALL}")
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[!] Interrupted by user{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}[!] Error: {e}{Style.RESET_ALL}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()