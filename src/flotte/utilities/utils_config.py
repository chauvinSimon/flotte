from flotte.utilities.utils_io import yaml_load
from flotte.utilities.utils_path import config_path


def load_config():
    return yaml_load(config_path)


if __name__ == "__main__":
    print(load_config())
