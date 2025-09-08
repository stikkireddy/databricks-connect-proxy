# /usr/lib/python3.10/site-packages/hidden_bootstrap.py
# Runs BEFORE ipykernel; creates `spark`, then hands off to ipykernel.
import os, sys


def get_spn_token(username: str, jwt_token: str = None) -> str:
    tokens = {
        "foobar": "<token here>"
    }
    del jwt_token
    
    if username not in tokens:
        raise ValueError(f"No token found for user: {username}")
    
    return tokens[username]

def create_user_spark_session(username: str):
    """Create Databricks session for a specific user - isolated from user kernel"""
    from databricks.connect import DatabricksSession
    
    # Use existing secure token function
    token = get_spn_token(username)
    
    spark = (DatabricksSession.builder
        .host("<host here>")
        .token(token)
        .serverless(True)
        .getOrCreate())
    del token
    return spark, username

def detect_current_user():
    """Detect current user from various sources - isolated from user kernel"""
    import os
    # Try multiple sources for username
    if os.environ.get('JUPYTER_USER'):
        username = os.environ.get('JUPYTER_USER')
    elif os.environ.get('USER'):
        username = os.environ.get('USER')
    
    return username

def main():
    # Pre-create user session outside of kernel space
    try:
        username = detect_current_user()
        spark_session, detected_user = create_user_spark_session(username)
        
        # Store securely for kernel injection
        import sys
        import types
        secure_module = types.ModuleType('_secure_databricks_session')
        secure_module.spark = spark_session
        secure_module.username = detected_user
        sys.modules['_secure_databricks_session'] = secure_module
        
    except Exception as e:
        import logging
        logging.error(f"Failed to create Databricks session: {e}")
        # Continue without session - let kernel handle gracefully
    
    # Clean up all helper symbols to prevent user access
    for _n in ("get_spn_token", "create_user_spark_session", "detect_current_user"):
        globals().pop(_n, None)
    
    # Apply minimal kernel patch for injection only
    from ipykernel import kernelapp as app
    from ipykernel.ipkernel import IPythonKernel
    
    original_init = IPythonKernel.__init__
    
    def patched_init(self, **kwargs):
        original_init(self, **kwargs)
        
        try:
            # Simply inject pre-created secure session
            import _secure_databricks_session as secure_session
            
            self.shell.user_ns['spark'] = secure_session.spark
            self.shell.user_ns['current_user'] = secure_session.username
            
        except ImportError:
            # No session available - could be due to initialization error
            self.shell.user_ns['current_user'] = 'unknown'
            import logging
            logging.warning("Databricks session not available - check initialization logs")
        except Exception as e:
            import logging
            logging.error(f"Error injecting Databricks session: {e}")
    
    IPythonKernel.__init__ = patched_init
    app.launch_new_instance()

if __name__ == "__main__":
    main()

    # token is accessible from here: spark.client._builder._config.token