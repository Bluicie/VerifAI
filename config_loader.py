# Utility to load config values from config.yaml
import yaml

def load_config(path='config.yaml'):
    with open(path, 'r') as f:
        return yaml.safe_load(f)

# Example usage
if __name__ == "__main__":
    config = load_config()
    print(config)
