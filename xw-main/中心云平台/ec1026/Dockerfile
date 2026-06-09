# 基础镜像
FROM python:3.9-slim-bullseye
ENV PROJECT_PROFILE=prod
ENV DEBIAN_FRONTEND=noninteractive

# 端口
ARG PORT=8000
ARG TIME_ZONE=Asia/Shanghai
ARG APT_MIRROR=https://mirrors.tuna.tsinghua.edu.cn

WORKDIR /app
COPY . /app/

RUN set -eux; \
    printf "deb ${APT_MIRROR}/debian bullseye main contrib non-free\n\
deb ${APT_MIRROR}/debian bullseye-updates main contrib non-free\n\
deb ${APT_MIRROR}/debian-security bullseye-security main contrib non-free\n" > /etc/apt/sources.list; \
    apt-get -o Acquire::Retries=10 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 update; \
    apt-get install -y --no-install-recommends --fix-missing \
      python3-dev default-libmysqlclient-dev build-essential; \
    rm -rf /var/lib/apt/lists/*

RUN python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn --upgrade pip
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn -r requirements_linux.txt
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn gunicorn

EXPOSE ${PORT}
CMD ["gunicorn", "-b", "0.0.0.0:8000", "EcDashboard.wsgi:application"]