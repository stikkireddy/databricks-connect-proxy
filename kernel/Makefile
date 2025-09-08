.PHONY: install-kernel uninstall-kernel list-kernels jupyter clean help

# Install the echo kernel
install-kernel:
	uv run jupyter kernelspec install kernel_specs/secure_kernel --user
	uv run jupyter kernelspec install kernel_specs/secure_kernel --sys-prefix

# Uninstall the echo kernel
uninstall-kernel:
	uv run jupyter kernelspec uninstall secure_kernel -y

# Reinstall the kernel (useful after changes)
reinstall-kernel: uninstall-kernel install-kernel

# List all available kernels
list-kernels:
	uv run jupyter kernelspec list

# Start Jupyter notebook server
jupyter:
	uv run jupyter notebook


jupyter-hub:
	uv run jupyterhub -f jupyterhub_config.py

# Clean up any running Jupyter processes
clean:
	pkill -f "jupyter"

# Test the kernel module directly
test-kernel:
	uv run python -m src.echo_kernel --help

# Show help
help:
	@echo "Available targets:"
	@echo "  install-kernel    - Install the echo kernel"
	@echo "  uninstall-kernel  - Remove the echo kernel"
	@echo "  reinstall-kernel  - Reinstall the kernel (useful after changes)"
	@echo "  list-kernels      - List all available kernels"
	@echo "  jupyter           - Start Jupyter notebook server"
	@echo "  jupyter-lab       - Start Jupyter lab server"
	@echo "  test-kernel       - Test the kernel module"
	@echo "  clean             - Kill any running Jupyter processes"
	@echo "  help              - Show this help message"