# pip3 config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
# pip3 config set global.extra-index-url 'https://pypi.org/simple https://mirrors.aliyun.com/pypi/simple/ https://mirror.baidu.com/pypi/simple'
# pip3 install --upgrade pip
# pip3 install -r requirements.txt
# pip uninstall opencv-python --yes
# pip install opencv-python-headless


set -e

python3 -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
python3 -m pip config set global.extra-index-url https://mirrors.aliyun.com/pypi/simple

python3 -m pip install --upgrade pip
python3 -m pip install --default-timeout=300 --retries=10 -r requirements.txt
