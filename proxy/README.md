# Databricks Connect Proxy

A reverse proxy server that enables secure connectivity between Spark clients and Databricks clusters through the Spark Connect protocol. This proxy acts as an intermediary, handling authentication, security, and protocol translation to provide seamless access to Databricks compute resources.

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage Examples](#usage-examples)
- [Directory Structure](#directory-structure)
- [Module Overview](#module-overview)
- [Configuration](#configuration)
- [Security](#security)
- [Development](#development)
- [License](#license)

## Overview

The Databricks Connect Proxy is a gRPC-based proxy server that facilitates secure connections between Spark clients and Databricks clusters. It implements the Spark Connect protocol, providing transparent proxying of all Spark Connect RPC methods while handling authentication, metadata forwarding, and security concerns.

This proxy is particularly useful for:
- Establishing secure connections to Databricks clusters from client applications
- Implementing additional security layers and monitoring
- Managing connection pooling and load balancing
- Providing centralized logging and debugging capabilities

## Key Features

- **Protocol Proxying**: Transparent proxying of Spark Connect protocol between clients and Databricks
- **Authentication**: Integration with Databricks SDK authentication
- **Security**: TLS/SSL support for encrypted client connections
- **Monitoring**: Request logging and gRPC channelz support for observability
- **Error Handling**: Proper gRPC error propagation and context management
- **Scalability**: Configurable thread pools and message size limits
- **Flexible Configuration**: Environment-based configuration with sensible defaults

## Requirements

### System Requirements
- Python >= 3.10
- Access to a Databricks workspace
- Network connectivity to Databricks compute clusters

### Dependencies

The project uses the following core dependencies:

```
databricks-connect >= 16.1.6    # Databricks SDK and Spark Connect client
grpcio-tools == 1.66.*          # gRPC Python tools and code generation
grpcio-channelz == 1.66.*       # gRPC debugging and monitoring
grpcio-status == 1.66.*         # gRPC status code handling
python-dotenv == 1.1.*          # Environment variable management
protobuf == 5.27.2              # Protocol Buffers runtime
```

### Development Dependencies
```
pytest                          # Testing framework
```

## Installation

1. **Install from source:**
```bash
git clone https://github.com/stikkireddy/databricks-connect-proxy
cd databricks-connect-proxy/proxy
pip install -e .
```

2. **Install development dependencies:**
```bash
pip install -e ".[dev]"
```

## Usage Examples

### Basic Usage

```python
from databricks_connect_proxy.server import serve
from databricks.sdk.core import Config

# Configure Databricks connection
config = Config(
    host="https://your-workspace.databricks.com",
    token="your-access-token",
    cluster_id="your-cluster-id"  # Optional for serverless
)

# Start the proxy server
server = serve(
    spark_connect_server_url="grpc://localhost:15002",
    port=15000,
    databricks_backend_config=config,
    wait=True
)
```

### With TLS/SSL Security

```python
from databricks_connect_proxy.server import serve
from databricks.sdk.core import Config

config = Config(
    host="https://your-workspace.databricks.com",
    token="your-access-token"
)

# Start server with TLS encryption
server = serve(
    spark_connect_server_url="grpc://localhost:15002",
    port=15000,
    databricks_backend_config=config,
    tls=["tls/server.crt", "tls/server.key"],  # Certificate and key files
    wait=True
)
```

### Environment Configuration

Create a `.env` file:
```env
DATABRICKS_HOST=https://your-workspace.databricks.com
DATABRICKS_TOKEN=your-access-token
DATABRICKS_CLUSTER_ID=your-cluster-id
LOG_LEVEL=INFO
PORT=15000
```

### Command Line Usage

```python
# Direct execution example
if __name__ == "__main__":
    import os
    from databricks.sdk.core import Config
    
    config = Config(
        host=os.getenv("DATABRICKS_HOST"),
        token=os.getenv("DATABRICKS_TOKEN"),
        cluster_id=os.getenv("DATABRICKS_CLUSTER_ID")
    )
    
    serve(
        spark_connect_server_url="grpc://localhost:15002",
        port=int(os.getenv("PORT", "15000")),
        databricks_backend_config=config,
        wait=True
    )
```

## Directory Structure

### Core Files

- **`__init__.py`** - Package initialization file
- **`server.py`** - Main proxy server implementation with gRPC servicer
- **`config.py`** - Configuration constants and default settings  
- **`security.py`** - Security interceptors for request metadata handling
- **`logger.py`** - Centralized logging configuration

### Cache Directory
- **`__pycache__/`** - Python bytecode cache files (auto-generated)

## Module Overview

### `server.py`
The primary module containing:

- **`DatabricksConnectProxyServicer`** - Main gRPC servicer class that implements the SparkConnectService
  - Proxies all Spark Connect RPC methods (ExecutePlan, AnalyzePlan, Config, etc.)
  - Handles session and cluster metadata forwarding
  - Provides error handling and context management

- **`LoggingInterceptor`** - Logs incoming gRPC connections and method calls

- **`serve()`** - Main server startup function that:
  - Configures gRPC server with threading and message size limits
  - Sets up TLS/SSL when certificates are provided
  - Initializes Databricks channel authentication
  - Starts the proxy server on specified port

- **`make_proxy_session_metadata()`** - Extracts and validates Databricks session/cluster IDs from request metadata

### `config.py`
Defines configuration constants:
- Default TLS certificate paths (`tls/server.crt`, `tls/server.key`)
- Server ports and URLs (default port: 50051)
- JWT authentication settings
- gRPC message size limits (128MB default)

### `security.py`
Contains the `BasicMetadataInterceptor` class that:
- Intercepts incoming gRPC requests
- Logs request metadata for debugging
- Provides a foundation for security enhancements

### `logger.py`
Sets up centralized logging with:
- Timestamp formatting
- Configurable log levels via `LOG_LEVEL` environment variable
- Standard output streaming
- Default INFO level logging

## Configuration

### Environment Variables

- `LOG_LEVEL` - Set logging level (DEBUG, INFO, WARNING, ERROR)
- `PORT` - Server port (default: varies by usage)
- `DATABRICKS_HOST` - Databricks workspace URL
- `DATABRICKS_TOKEN` - Databricks access token
- `DATABRICKS_CLUSTER_ID` - Target cluster ID (optional for serverless)

### Server Parameters

- `spark_connect_server_url` - Target Spark Connect server endpoint
- `port` - Local server port to bind to
- `databricks_backend_config` - Databricks SDK configuration object
- `tls` - Optional TLS certificate and key file paths
- `grpc_max_message_size` - Maximum gRPC message size (default: 128MB)

## Security

The proxy implements several security features:

- **TLS/SSL Encryption**: Optional TLS support for encrypted client connections
- **Authentication**: Integration with Databricks SDK authentication mechanisms
- **Metadata Validation**: Proper validation of session and cluster IDs
- **Request Interceptors**: Extensible security interceptor framework
- **Error Handling**: Secure error propagation without information leakage

## Development

### Project Structure
```
proxy/
├── src/databricks_connect_proxy/
│   ├── __init__.py
│   ├── server.py          # Main proxy implementation
│   ├── config.py          # Configuration constants
│   ├── security.py        # Security interceptors
│   └── logger.py          # Logging setup
├── pyproject.toml         # Project configuration
└── README.md             # This file
```

### Running Tests
```bash
pytest
```

### Building the Package
```bash
python -m build
```

## Attribution

This proxy server implementation is based on the original work from [gizmodata/spark-connect-proxy](https://github.com/gizmodata/spark-connect-proxy/tree/main). The code has been adapted and enhanced to demonstrate secure authentication patterns for Databricks connectivity.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

**Author**: Sri Tikkireddy (sri.tikkireddy@databricks.com)  
**Homepage**: https://github.com/stikkireddy/databricks-connect-proxy