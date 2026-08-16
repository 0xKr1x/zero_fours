# ZeroFours: 403/401 Bypass Scanner

### "Break the 403, Own the 200"

---

<div align="center">
  <img src="/img/logo.png" alt="Zero Fours Logo" width="400" />
</div>

---

<div align="center">
  <h1>🛡️ ZeroFours 🛡️</h1>
  <p><strong>ZeroFours is a high-performance, asynchronous, plugin-based vulnerability scanner built to automate authorization and access control bypass checks on web endpoints (such as `HTTP 403 Forbidden` and `HTTP 401 Unauthorized`).</strong></p>
</div>

---

## 1. Key Architectural Advantages Over Other Tools

While GitHub hosts several bypass scripts (e.g. `dontgo403`, `bypass-403`), ZeroFours offers distinct architectural advantages:

| Feature                 | ZeroFours v2.0                                                                                                                           | Traditional Bypass Tools (e.g., standard Python/Go scripts)                                     |
| :---------------------- | :--------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------- |
| **I/O Engine**          | **Asynchronous (`asyncio` + `httpx`)**                                                                                                   | Synchronous Multi-threading (`requests` inside ThreadPool) or slow sequential loops.            |
| **Extensibility**       | **Dynamic Plugin System (Open-Closed Principle)**: Drop a new module subclassing `BaseBypassModule` in `/modules` and it auto-registers. | Hardcoded imports and conditionals. Adding a technique requires rewriting the main codebase.    |
| **Proxy Rotation**      | **Smart TCP Client Pools**: Dynamically rotates traffic across proxy connections, reuse-sharing TCP sockets for low overhead.            | Basic proxy setups that establish a fresh TCP connection on every request, introducing latency. |
| **Path Builders**       | **Fixed Pre-Path / Endpath Logic**: Correctly handles traversals vs queries, preventing broken paths like `/admin//.html`.               | Basic URL string joining that breaks when targets contain query params.                         |
| **Concurrency Control** | **Async Semaphore Throttle**: Precise rate limits across all concurrent modules in a single-threaded loop.                               | Heavy OS thread-context switching overhead under high concurrencies.                            |

---

## 2. Integrated Tricks & Techniques Count

ZeroFours utilizes a massive array of active bypass vectors. Our file count totals **6,364 active techniques**:

- **Headers (`headers.txt`)**: `5,943` techniques. Includes custom authentication bypasses (`Authorization`, tokens), geolocation overrides (`X-Client-IP`), cache smuggling, and gateway spoofing (`X-Original-URL: /{path}`, `X-Rewrite-URL`, `X-Override-URL`).
- **Path Manipulations (`paths.txt`)**: `266` techniques. Covers traversal variations (`/..;/`, `/%2e%2e/`), segment overrides (e.g., `;`, `?`), path parameter overrides, Nginx/Flask/Spring Boot bypass characters, and double URL encoding tricks.
- **Endpath Suffixes (`endpaths.txt`)**: `52` techniques. Focuses on directory boundary overrides appended directly to targets (e.g. `.json`, `.css`, `?wsdl`, `/`, `%00`).
- **IP Address Proxies (`ip_addresses.txt`)**: `52` techniques. Spoofs host header routing values utilizing variations (e.g., `0177.0000.0000.0001`, `0x7F000001`, `127.1`, IPv6 equivalents).
- **HTTP Methods (`methods.txt`)**: `19` techniques. Tests verb tampering (e.g. `GET`, `POST`, `HEAD`, `OPTIONS`, `PUT`, `TRACE`, `PATCH`, `TRACK`, `CONNECT`, `POUET`, `VERSION-CONTROL`).
- **URL Encodings (`encodings.txt`)**: `14` techniques. Focuses on double URL encoding slashes/dots (e.g. `%252f`, `%ef%bc%8f`, `%c0%ae%c0%ae`).
- **Ports (`ports.txt`)**: `10` techniques. Verifies alternative port bindings (e.g., `:8443`, `:8080`, `:4443`).
- **Protocols (`protocols.txt`)**: `4` techniques. Tests scheme smuggling (e.g., request redirection protocols).
- **SQLi & WAF Bypasses (`sqli.txt`)**: `4` techniques. Tests WAF behavior under basic logical bypass expressions.
- **Wayback Snapshot Archival Check**: Query lookup for cached API paths on `archive.org`.
- **Asynchronous Race Condition Test**: Parallel burst execution (`asyncio.gather`) to catch race condition windows in authentication checks.

---

## 3. Installation & Usage

### Setup

```bash
# Install dependencies
pip install -r requirements.txt
```

### Basic Scan

Check a single target URL using default settings:

```bash
python main.py -u https://example.com/admin
```

### Multi-target Scan

Scan a list of endpoints and export findings to JSON:

```bash
python main.py -l urls.txt -o results.json
```

### High-Concurrency & Rate Throttled Scan

Scale to 30 concurrent request tasks with a 100ms delay between tests:

```bash
python main.py -u https://example.com/admin -t 30 -d 100
```

### Advanced Scan (Wayback Machine + Proxies + Race Condition Test)

Chain multiple advanced modules together with rotating proxies:

```bash
python main.py -u https://example.com/admin -p proxies.txt -w --race --race-requests 500 --race-threads 10
```

### Complete CLI Options

```text
Target Options:
  -u, --url       Target URL to test
  -l, --list      File containing a list of target URLs

Scanning Options:
  -p, --proxy     Proxy list file (e.g., HTTP/SOCKS). Rotated automatically per connection.
  -t, --threads   Number of concurrent async requests (default: 10)
  -d, --delay     Delay in milliseconds between requests (default: 0)
  -w, --wayback   Check Wayback Machine for historical endpoints
  -H, --header    Custom header injection (e.g., -H "Authorization: Bearer XXX")
  -a, --useragent Custom User-Agent string
  -o, --output    Output results to a JSON file
  --timeout       Request timeout in seconds (default: 10)
  --retries       Number of retries on connection failure (default: 2)
  --no-color      Disable colored console output

Race Condition:
  --race          Enable race condition bypass testing
  --race-requests Number of concurrent requests to burst (default: 300)
  --race-threads  Semaphore limit for race condition burst (default: 6)
```

---

## 4. Understanding Output & Results

ZeroFours automatically categorizes and color-codes HTTP responses based on the HTTP status codes:

- **[SUCCESS] (Green)**: `200`-`299` HTTP responses. Indicates a potential authorization bypass!
- **[REDIRECT] (Yellow)**: `300`-`399` HTTP responses. Indicates redirection, useful for tracking endpoint behavior. (Displayed in verbose mode).
- **[FORBIDDEN] (Red)**: `400`-`499` HTTP responses. Indicates the bypass failed and access was denied. (Displayed in verbose mode).
- **[SERVER] (Cyan)**: `500`-`599` HTTP responses. Indicates server-side errors, potential crashes, or WAF blocks.

At the end of a scan, a summary is provided:

```text
======================================================================
Scan Summary
======================================================================

URL: https://example.com/admin
    Successful (2xx): 4
    Redirects (3xx): 0
    Errors (4xx): 6358
    Server Errors (5xx): 2
```

---

## 4. Architecture Overview

### Plugin System

Adding a new bypass technique is simple. Create a python file inside `modules/` and subclass `BaseBypassModule`:

```python
from modules.base import BaseBypassModule
from modules.utils import safe_request_async

class CustomBypass(BaseBypassModule):
    @property
    def name(self) -> str:
        return "Custom Header Trick"

    @property
    def payload_key(self) -> str:
        return "custom"  # maps to payloads/custom.txt

    async def test(self, payload: str, client) -> dict:
        headers = {"X-My-Header": payload}
        response = await safe_request_async(client, self.target, headers=headers)
        if response:
            return {
                'type': 'custom',
                'technique': payload,
                'status_code': response.status_code,
                'content_length': len(response.content),
                'url': self.target
            }
```

ZeroFours discovers this class at startup, imports it, loads `payloads/custom.txt`, and queues its test cases into the async worker pool.
