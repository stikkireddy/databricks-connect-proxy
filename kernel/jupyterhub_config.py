# jupyterhub_config.py
c = get_config()

# Use the custom authenticator
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from basic_authenticator import StaticAuthenticator
c.JupyterHub.authenticator_class = StaticAuthenticator

# (optional) restrict to this single user
c.Authenticator.allowed_users = {"foobar"}

# Fix hostname resolution issues by binding to localhost
c.JupyterHub.ip = '127.0.0.1'
c.JupyterHub.port = 8000

# Custom spawner for non-system users
from jupyterhub.spawner import LocalProcessSpawner
import os

class SimpleCustomSpawner(LocalProcessSpawner):
    def user_env(self, env):
        """Set up proper environment for custom user"""
        # Use current project environment
        project_root = "<project root where your venv is>"
        venv_bin = f"{project_root}/.venv/bin"
        
        env.update({
            'USER': self.user.name,
            'JUPYTER_USER': self.user.name,  # Pass username to kernel
            'HOME': project_root,  # Use project as home
            'SHELL': '/bin/bash',
            'PATH': f"{venv_bin}:{env.get('PATH', '')}",
            'PYTHONPATH': project_root,
            'VIRTUAL_ENV': f"{project_root}/.venv",
        })
        return env
    
    def get_env(self):
        """Override to avoid system user lookup"""
        env = super().get_env()
        return self.user_env(env)
    
    def make_preexec_fn(self, name):
        """Override to skip user switching for custom users"""
        # Don't try to switch to system user for custom users
        return None

c.JupyterHub.spawner_class = SimpleCustomSpawner
c.Spawner.default_url = '/lab'
c.Spawner.cmd = ['<path to your venv>/bin/jupyter-labhub']

# Set secure_kernel as the default kernel
c.Spawner.default_kernel_name = 'secure_kernel'

# (optional) simple in-memory state (no db file on disk)
# c.JupyterHub.db_url = "sqlite:///:memory:"

# Example spawner config (defaults are fine; include if you want custom)
# from jupyterhub.spawner import SimpleLocalProcessSpawner
# c.JupyterHub.spawner_class = SimpleLocalProcessSpawner