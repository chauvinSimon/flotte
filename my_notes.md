to create the project:

```bash
mkdir flotte
cd flotte
uv init --package
uv venv .venv
source .venv/bin/activate
conda deactivate
uv add colorlog
python --version

# pycharm: right-click the `src` folder and select "Mark directory as" "Sources root"
```

to add dependencies:

```bash
uv add matplotlib
uv add PyYAML
...
```

---

to install after `git clone`:

```bash
git clone https://github.com/chauvinSimon/flotte.git
cd flotte

# Create and activate the virtual environment
uv venv .venv
source .venv/bin/activate

# Install exactly the dependencies (and versions)
uv sync

# Adjust the configuration file
[`config.yaml`](config.yaml)

# Run the project
python -m flotte
```
