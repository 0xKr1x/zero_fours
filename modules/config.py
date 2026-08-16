"""
ZeroFours - Scan Configuration
Made with ❤️ by github.com/0xkr1x
"""

from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class ScanConfig:
    """Class to encapsulate all scan parameters"""
    threads: int = 10
    delay: int = 0
    verbose: bool = False
    wayback: bool = False
    custom_headers: List[str] = field(default_factory=list)
    user_agent: str = "Mozilla/5.0 (compatible; ZeroFours/2.0)"
    timeout: int = 10
    retries: int = 2
    no_color: bool = False
    output: Optional[str] = None
    race_condition: bool = False
    race_requests: int = 300
    race_threads: int = 6
    proxies: List[str] = field(default_factory=list)
