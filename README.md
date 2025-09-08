# Databricks Connect Proxy

A comprehensive reference implementation for secure, authenticated access to Databricks Spark resources through proxy servers and custom Jupyter kernels. This project demonstrates how to manage authentication and provide secure connectivity to Databricks serverless compute or dedicated clusters while obfuscating credentials from end users.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Components](#project-components)
  - [Proxy Server](#proxy-server)
  - [Secure Jupyter Kernel](#secure-jupyter-kernel)
- [Getting Started](#getting-started)
- [Use Cases](#use-cases)
- [Security Features](#security-features)
- [License](#license)
- [Contributing](#contributing)

## Overview

This repository provides two complementary components for secure Databricks connectivity:

1. **gRPC Proxy Server** - A reverse proxy that handles Spark Connect protocol communication with Databricks clusters while managing authentication centrally
2. **Secure Jupyter Kernel** - A custom kernel for JupyterHub that provides isolated, authenticated Databricks sessions for multiple users

Together, these components enable organizations to:
- Centralize Databricks authentication and credential management
- Provide secure multi-user access to Databricks resources
- Implement additional security layers and monitoring
- Support both serverless compute and dedicated clusters

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌──────────────────┐
│                 │    │                 │    │                  │
│  Client Apps    │◄──►│  Proxy Server   │◄──►│   Databricks     │
│  Jupyter Labs   │    │  (Auth Layer)   │    │   Clusters       │
│                 │    │                 │    │   Serverless     │
└─────────────────┘    └─────────────────┘    └──────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │                 │
                       │   Secure        │
                       │   Jupyter       │
                       │   Kernel        │
                       │                 │
                       └─────────────────┘
```

The proxy server acts as an authentication gateway, while the Jupyter kernel provides secure, isolated sessions for interactive data analysis.

## Project Components

### Proxy Server

**Location**: [`/proxy`](./proxy/)  
**Documentation**: [Proxy README](./proxy/README.md)

A gRPC-based reverse proxy server that:
- Implements the Spark Connect protocol
- Handles Databricks SDK authentication
- Supports TLS/SSL encryption
- Provides request logging and monitoring
- Manages session and cluster metadata forwarding

**Key Features**:
- Transparent protocol proxying
- Configurable security interceptors
- Thread pool management
- Message size optimization
- Error handling and propagation

### Secure Jupyter Kernel

**Location**: [`/kernel`](./kernel/)  
**Documentation**: [Kernel README](./kernel/README.md)

A custom Jupyter kernel for JupyterHub that:
- Provides isolated Databricks sessions per authenticated user
- Manages credential security and token isolation
- Integrates with JupyterHub authentication
- Supports both serverless and cluster-based compute

**Key Features**:
- Multi-user session isolation
- Secure credential management
- Automatic Spark session initialization
- JupyterHub integration
- Serverless and cluster support

## Getting Started

### Prerequisites

- Python >= 3.10
- Access to a Databricks workspace
- Databricks personal access tokens
- Virtual environment (recommended)

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/stikkireddy/databricks-connect-proxy
   cd databricks-connect-proxy
   ```

2. **Set up proxy server**:
   ```bash
   cd proxy
   pip install -e .
   # See proxy/README.md for detailed setup
   ```

3. **Set up Jupyter kernel**:
   ```bash
   cd ../kernel
   # Configure settings in configuration files
   make install-kernel
   make jupyter-hub
   # See kernel/README.md for detailed setup
   ```

### Detailed Setup

- **Proxy Server Setup**: Follow the comprehensive guide in [`proxy/README.md`](./proxy/README.md)
- **Jupyter Kernel Setup**: Follow the step-by-step instructions in [`kernel/README.md`](./kernel/README.md)

## Use Cases

### Enterprise Data Platform
- **Centralized Authentication**: Manage Databricks credentials centrally without exposing them to end users
- **Multi-tenant Access**: Support multiple teams and users with isolated sessions
- **Security Compliance**: Implement additional security layers and audit logging

### Educational Environments
- **Classroom Deployment**: Provide students with secure access to Databricks resources
- **Credential Management**: Prevent credential exposure while maintaining functionality
- **Resource Isolation**: Ensure students can't access each other's work or credentials

### Development Teams
- **Development Proxy**: Route development traffic through a secure proxy
- **Debugging and Monitoring**: Centralize logging and request monitoring
- **Testing Environments**: Create isolated testing environments with managed credentials

### Data Science Workflows
- **Interactive Analysis**: Secure Jupyter notebook access to Databricks
- **Collaborative Work**: Multi-user environments with proper isolation
- **Resource Management**: Control access to different cluster configurations

## Security Features

### Authentication & Authorization
- **Centralized Token Management**: Databricks tokens managed securely by the proxy
- **User Isolation**: Each user gets isolated sessions and cannot access others' credentials
- **JupyterHub Integration**: Leverages JupyterHub's authentication mechanisms

### Network Security
- **TLS/SSL Support**: Optional encryption for all client connections
- **Proxy Architecture**: Client applications never directly connect to Databricks
- **Request Validation**: Proper validation of session and cluster metadata

### Monitoring & Auditing
- **Request Logging**: Comprehensive logging of all proxy requests
- **Connection Monitoring**: gRPC channelz support for connection observability
- **Error Tracking**: Secure error propagation without credential exposure

### Credential Protection
- **Token Obfuscation**: User applications never see actual Databricks tokens
- **Environment Isolation**: Credentials stored separately from user code
- **Secure Forwarding**: Authentication headers managed by the proxy layer

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**Author**: Sri Tikkireddy (sri.tikkireddy@databricks.com)  
**Homepage**: https://github.com/stikkireddy/databricks-connect-proxy

## Attribution

This project is based on the original work from [gizmodata/spark-connect-proxy](https://github.com/gizmodata/spark-connect-proxy/tree/main). The proxy server implementation has been adapted and enhanced to demonstrate secure authentication patterns and multi-user scenarios.

## Contributing

This is a reference implementation designed to demonstrate secure patterns for Databricks connectivity. Contributions are welcome, particularly:

- Security enhancements and best practices
- Additional authentication methods
- Monitoring and observability improvements
- Documentation and examples

Please ensure any contributions maintain the security-first approach of this project.

---

**Note**: This is a reference implementation intended for educational and demonstration purposes. For production use, please review and adapt the security measures according to your organization's requirements.
