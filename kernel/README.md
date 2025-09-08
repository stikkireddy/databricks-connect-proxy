# Secure Databricks Kernel for JupyterHub

This directory contains a secure Jupyter kernel that provides authenticated access to Databricks Spark sessions through JupyterHub.

## Architecture

The kernel creates isolated Databricks sessions for each authenticated user, preventing credential exposure while maintaining secure access to Spark resources.

## Setup Instructions

### 1. Configuration Files to Update

#### A. `jupyterhub_config.py`
Update the following placeholders:
- **Line 26**: Replace `<project root where your venv is>` with your actual project root path
- **Line 52**: Replace `<path to your venv>/bin/jupyter-labhub` with your actual virtual environment path

Example:
```python
project_root = "/Users/sri.tikkireddy/PycharmProjects/databricks-connect-proxy"
c.Spawner.cmd = ['/Users/sri.tikkireddy/PycharmProjects/databricks-connect-proxy/.venv/bin/jupyter-labhub']
```

#### B. `basic_authenticator.py`
Update the authentication credentials:
- **Line 5**: Set `valid_user` to your desired username
- **Line 6**: Set `valid_pwd` to your desired password

Example:
```python
valid_user = "your_username"
valid_pwd = "your_secure_password"
```

#### C. `src/secure_kernel.py`
Update the Databricks connection details:
- **Line 8**: Replace `<token here>` with the actual Databricks token for the user
- **Line 25**: Replace `<host here>` with your Databricks workspace URL

Example:
```python
tokens = {
    "your_username": "dapi...."
}

spark = (DatabricksSession.builder
    .host("https://your-workspace.cloud.databricks.com")
    .token(token)
    .serverless(True)
    .getOrCreate())
```

#### D. `kernel_specs/secure_kernel/kernel.json`
Update the Python path:
- **Line 12**: Replace `<project root where your venv is>` with your actual project root path

Example:
```json
"env": {
  "PYTHONPATH": "/Users/sri.tikkireddy/PycharmProjects/databricks-connect-proxy"
}
```

### 2. Installation

1. **Install the kernel**:
   ```bash
   make install-kernel
   ```

2. **Verify installation**:
   ```bash
   make list-kernels
   ```
   You should see "secure_kernel" listed.

### 3. Usage

1. **Start JupyterHub**:
   ```bash
   make jupyter-hub
   ```
   This will start JupyterHub on `http://127.0.0.1:8000`

2. **Access JupyterHub**:
   - Open your browser to `http://127.0.0.1:8000`
   - Login with the credentials set in `basic_authenticator.py`

3. **Create a new notebook**:
   - Click "New" and select "Secure Kernel"
   - The kernel will automatically create a `spark` session connected to Databricks
   - You'll have access to `spark` and `current_user` variables

### 4. Available Variables

Once connected, your notebook will have:
- `spark`: Authenticated Databricks Spark session
- `current_user`: Current authenticated username

Example usage:
```python
# Check current user
print(f"Current user: {current_user}")

# Use Spark session
df = spark.sql("SELECT 1 as test")
df.show()

# Access Databricks tables
spark.sql("SHOW DATABASES").show()
```

### 5. Security Features

- **Token Isolation**: User tokens are loaded securely and not exposed to the kernel namespace
- **User Authentication**: Only authenticated users can access their respective Databricks sessions
- **Session Isolation**: Each user gets their own isolated Spark session
- **Credential Protection**: Databricks tokens are not accessible from user code

### 6. Troubleshooting

#### Check kernel logs:
```bash
# View JupyterHub logs for kernel startup issues
tail -f jupyterhub.log
```

#### Test kernel module directly:
```bash
make test-kernel
```

#### Reinstall kernel after changes:
```bash
make reinstall-kernel
```

#### Clean up processes:
```bash
make clean
```

### 7. Development Commands

- `make install-kernel`: Install the secure kernel
- `make uninstall-kernel`: Remove the kernel
- `make reinstall-kernel`: Reinstall after changes
- `make list-kernels`: List all available kernels
- `make jupyter-hub`: Start JupyterHub server
- `make clean`: Kill running Jupyter processes
- `make help`: Show all available commands

### 8. Prerequisites

- Python virtual environment with required packages
- Databricks workspace access
- Valid Databricks personal access tokens
- JupyterHub and JupyterLab installed in your environment

### 9. Notes

- The kernel uses serverless compute by default (`.serverless(True)`)
- If you need cluster-based compute, modify the session builder in `secure_kernel.py`
- Multiple users can be supported by adding more entries to the `tokens` dictionary
- The authenticator can be replaced with more sophisticated authentication methods as needed