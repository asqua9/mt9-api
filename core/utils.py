import yaml

def load_config(path="config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)

def save_config(cfg, path="config.yaml"):
    with open(path, "w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)