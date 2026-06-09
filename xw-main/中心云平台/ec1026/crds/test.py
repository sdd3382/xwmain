import yaml

# 读取YAML文件
with open('nginx-pod.yaml', 'r') as file:
    data = yaml.load(file, Loader=yaml.FullLoader)

# 将YAML数据转换为字符串
yaml_str = yaml.dump(data, default_flow_style=False)

print({yaml_str})