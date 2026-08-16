"""
ZeroFours - Utility Functions
Made with ❤️ by github.com/0xkr1x
"""

import os
import json
import random
import requests
import urllib3
import httpx
from colorama import Fore, Style
from urllib.parse import urlparse

# Suppress SSL certificate verification warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def print_banner():
    """Print the ASCII banner"""
    banner = f"""
{Fore.MAGENTA}  ███████╗███████╗██████╗  ██████╗ ███████╗ ██████╗ ██╗   ██╗██████╗ ███████╗
{Fore.MAGENTA}  ╚══███╔╝██╔════╝██╔══██╗██╔═══██╗██╔════╝██╔═══██╗██║   ██║██╔══██╗██╔════╝
{Fore.MAGENTA}    ███╔╝ █████╗  ██████╔╝██║   ██║█████╗  ██║   ██║██║   ██║██████╔╝███████╗
{Fore.MAGENTA}   ███╔╝  ██╔══╝  ██╔══██╗██║   ██║██╔══╝  ██║   ██║██║   ██║██╔══██╗╚════██║
{Fore.MAGENTA}  ███████╗███████╗██║  ██║╚██████╔╝██║     ╚██████╔╝╚██████╔╝██║  ██║███████║
{Fore.MAGENTA}  ╚══════╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝      ╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚══════╝
{Style.RESET_ALL}
{Fore.CYAN}                    ZeroFours v1.0 - 403/401 Bypass Tool{Style.RESET_ALL}
{Fore.WHITE}                     Made with ❤️ by github.com/0xkr1x{Style.RESET_ALL}
{Fore.YELLOW}                      "Break the 403, Own the 200"{Style.RESET_ALL}
"""
    print(banner)

def color_status(code):
    """Return color based on status code"""
    if 200 <= code < 300:
        return Fore.GREEN
    elif 300 <= code < 400:
        return Fore.YELLOW
    elif 400 <= code < 500:
        return Fore.RED
    elif 500 <= code < 600:
        return Fore.CYAN
    return Fore.WHITE

def load_payloads(file_path):
    """Load payloads from a text file"""
    payloads = []
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        payloads.append(line)
        else:
            print(f"{Fore.YELLOW}[!] Warning: {file_path} not found{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}[!] Error loading {file_path}: {e}{Style.RESET_ALL}")
    return payloads

def load_proxies(file_path):
    """Load proxies from file"""
    proxies = []
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Ensure proxy has a protocol scheme
                        if not line.startswith(('http://', 'https://', 'socks4://', 'socks5://')):
                            line = 'http://' + line
                        proxies.append(line)
        else:
            print(f"{Fore.YELLOW}[!] Warning: {file_path} not found{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}[!] Error loading proxies: {e}{Style.RESET_ALL}")
    return proxies

def load_urls(file_path):
    """Load URLs from file"""
    urls = []
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        urls.append(line)
        else:
            print(f"{Fore.RED}[!] Error: {file_path} not found{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}[!] Error loading URLs: {e}{Style.RESET_ALL}")
    return urls

def save_results(output_file, all_results):
    """Save results to JSON file"""
    try:
        output = {
            'timestamp': __import__('datetime').datetime.now().isoformat(),
            'results': {}
        }
        
        for url, results in all_results.items():
            output['results'][url] = []
            for result in results:
                if result:
                    output['results'][url].append({
                        'type': result.get('type', 'unknown'),
                        'technique': result.get('technique', ''),
                        'status_code': result.get('status_code', 0),
                        'content_length': result.get('content_length', 'N/A'),
                        'url': result.get('url', url)
                    })
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2)
        print(f"\n{Fore.GREEN}[+] Results saved to {output_file}{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}[!] Error saving results: {e}{Style.RESET_ALL}")

def get_random_user_agent():
    """Get a random user agent"""
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (Windows NT 10.0; rv:109.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
        "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
    ]
    return random.choice(user_agents)

def safe_request(url, method="GET", headers=None, data=None, proxies=None,
                 timeout=10, retries=2, allow_redirects=True, verify=False):
    """Make HTTP request with retry logic"""
    if headers is None:
        headers = {}
    
    # Add random User-Agent if not present
    if 'User-Agent' not in headers:
        headers['User-Agent'] = get_random_user_agent()
    
    # Get random proxy if available
    proxy = None
    if proxies:
        proxy = {"http": random.choice(proxies), "https": random.choice(proxies)}
    
    for attempt in range(retries):
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                data=data,
                timeout=timeout,
                proxies=proxy,
                allow_redirects=allow_redirects,
                verify=verify
            )
            return response
        except requests.exceptions.RequestException as e:
            if attempt == retries - 1:
                return None
            continue
    return None

async def safe_request_async(client, url, method="GET", headers=None, content=None,
                             timeout=10, retries=2, follow_redirects=True):
    """Make async HTTP request with retry logic using httpx"""
    if headers is None:
        headers = {}
    
    if 'User-Agent' not in headers:
        headers['User-Agent'] = get_random_user_agent()
        
    for attempt in range(retries):
        try:
            response = await client.request(
                method=method,
                url=url,
                headers=headers,
                content=content,
                timeout=timeout,
                follow_redirects=follow_redirects,
            )
            return response
        except Exception:
            if attempt == retries - 1:
                return None
            continue
    return None