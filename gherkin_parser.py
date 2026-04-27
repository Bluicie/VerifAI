# Parses Gherkin test cases

def parse_gherkin(file_path):
    steps = []
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line.startswith(('Given', 'When', 'Then', 'And', 'But')):
                steps.append(line)
    return steps
